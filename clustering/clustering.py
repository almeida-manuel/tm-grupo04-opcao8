from __future__ import annotations

from typing import Any, ClassVar, Dict, Optional, Sequence, Tuple

import numpy as np, pandas as pd, matplotlib.pyplot as plt
from hdbscan.validity import validity_index
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from numpy.typing import NDArray
from sklearn.base import ClusterMixin
from sklearn.cluster import KMeans, DBSCAN, HDBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    normalized_mutual_info_score,
    silhouette_score,
)
from sklearn.neighbors import NearestNeighbors

FloatArray = NDArray[np.float64]
LabelArray = NDArray[np.int_]


class ClusterComparison:
    '''
    Ajusta, compara e representa graficamente o KMeans, o DBSCAN e o HDBSCAN
    sobre os mesmos dados (achei mais conveniente testarmos).

    Parâmetros:
    - X (ndarray): dados a agrupar, com forma (n_amostras, n_atributos). No caso
      de texto, usar os embeddings reduzidos (p. ex., a saída do UMAP) e não os
      embeddings originais.
    - metric (str, por omissão 'euclidean'): métrica usada no coeficiente de
      silhueta. Usar 'cosine' para embeddings.
    - random_state (int, por omissão 79): semente do KMeans e da projeção 2D
      usada nos gráficos.
    - coords (ndarray, opcional): coordenadas 2D usadas APENAS para os gráficos.
      Se for None, usa-se X quando tem 2 colunas; caso contrário, o PCA(2) de X.
    - true_labels (sequence, opcional): rótulos reais usados apenas por evaluate()
      para calcular ARI e NMI; nunca são usados para ajustar os modelos.
    '''

    NAMES: ClassVar[Tuple[str, ...]] = ('KMeans', 'DBSCAN', 'HDBSCAN')

    def __init__(self, X: FloatArray, metric: str = 'euclidean',
                 random_state: int = 79,
                 coords: Optional[FloatArray] = None,
                 true_labels: Optional[Sequence[Any]] = None) -> None:
        self.X: FloatArray = np.asarray(X)
        self.true_labels: Optional[NDArray[Any]] = (
            None if true_labels is None else np.asarray(true_labels)
        )
        if (self.true_labels is not None
                and (self.true_labels.ndim != 1
                     or len(self.true_labels) != len(self.X))):
            raise ValueError(
                f'true_labels must be a 1D sequence with {len(self.X)} labels.'
            )
        self.metric: str = metric
        self.random_state: int = random_state
        self.coords: FloatArray = self._plot_coords(coords)
        self.models: Dict[str, ClusterMixin] = {}    # nome -> estimador ajustado
        self.labels: Dict[str, LabelArray] = {}      # nome -> etiquetas (-1 = ruído)
        self.results: Optional[pd.DataFrame] = None  # DataFrame devolvido por evaluate()

    def _plot_coords(self, coords: Optional[FloatArray]) -> FloatArray:
        if coords is not None:
            return np.asarray(coords)
        if self.X.shape[1] == 2:
            return self.X
        return PCA(2, random_state=self.random_state).fit_transform(self.X)

    # Auxiliares para escolher parâmetros
    def optimal_nclusters(self, k_max: int = 10, plot_: bool = True,
                          color_: str = '#30bf8b') -> Optional[int]:
        '''
        Escolhe o k do KMeans a partir da inércia e da silhueta, para k = 2..k_max.

        Se plot_ for False, devolve o k com a silhueta mais alta; caso contrário,
        mostra as curvas de inércia e de silhueta e devolve None.
        '''
        ks = list(range(2, k_max + 1))
        wcss: list[float] = []
        silh: list[float] = []
        for k in ks:
            km = KMeans(n_clusters=k, random_state=self.random_state).fit(self.X)
            wcss.append(float(km.inertia_))
            silh.append(float(silhouette_score(self.X, km.labels_, metric=self.metric)))
        best_k = ks[int(np.argmax(silh))]

        if not plot_:
            return best_k

        fig, axs = plt.subplots(ncols=2, figsize=(12, 4))
        axs[0].plot(ks, wcss, ':o', color=color_)
        axs[0].set_title('Inertia')
        axs[1].plot(ks, silh, ':o', color=color_)
        axs[1].plot(best_k, max(silh), 'x', color='k', markersize=10)
        axs[1].set_title(f'Silhouette (best k = {best_k})')
        for ax in axs:
            ax.set_xlabel('Number of clusters')
        plt.show()
        return None

    def plot_eps_values(self, n_neighbors: int = 10, ylim: Optional[float] = None,
                        color_: str = '#30bf8b') -> None:
        '''
        Curva de k-distâncias para escolher o eps do DBSCAN: procurar o cotovelo.
        A curva é a distância de cada ponto ao seu k-ésimo vizinho.
        '''
        dist, _ = NearestNeighbors(n_neighbors=n_neighbors).fit(self.X).kneighbors(self.X)
        plt.plot(np.sort(dist[:, -1]), ':', color=color_)
        if ylim:
            plt.ylim(0, ylim)
        plt.title('Finding the Optimal eps Value')
        plt.show()

    # Ajustar, avaliar, visualizar
    def fit(self, k: Optional[int] = None,
            dbscan_params: Optional[Dict[str, Any]] = None,
            hdbscan_params: Optional[Dict[str, Any]] = None) -> ClusterComparison:
        '''
        Ajusta os três modelos. Se k for None, é escolhido por optimal_nclusters.
        dbscan_params / hdbscan_params são dicionários passados a cada estimador,
        p. ex., dbscan_params={'eps': .6, 'min_samples': 10}.
        Os modelos ajustados ficam em self.models e as etiquetas em self.labels.
        '''
        k = k or self.optimal_nclusters(plot_=False)
        self.models = {
            'KMeans': KMeans(n_clusters=k, random_state=self.random_state),
            'DBSCAN': DBSCAN(**(dbscan_params or {})),
            'HDBSCAN': HDBSCAN(**{'copy': True, **(hdbscan_params or {})}),
        }
        for name, model in self.models.items():
            model.fit(self.X)
            self.labels[name] = model.labels_
        return self

    def evaluate(self) -> pd.DataFrame:
        '''
        DataFrame com uma linha por método, ordenado por silhueta (melhor primeiro).

        As métricas usam apenas os pontos que não são ruído (etiqueta != -1); a
        percentagem de ruído é indicada à parte em 'Noise (%)'. Se true_labels
        foi fornecido, ARI e NMI também são calculados nesses pontos atribuídos.
        Silhueta e Calinski-Harabasz: quanto mais alto, melhor.
        '''
        if not self.labels:
            raise RuntimeError('Call fit() first.')
        rows: Dict[str, Dict[str, float | int]] = {}
        for name, lab in self.labels.items():
            mask = lab != -1
            n_clusters = len(set(lab[mask]))
            row = {'Clusters': n_clusters,
                   'Noise (%)': int(round(100 * (1 - mask.mean()))),
                   'Silhouette': np.nan, 'Calinski-Harabasz': np.nan,
                   'DBCV': np.nan}
            if self.true_labels is not None:
                row['ARI'] = np.nan
                row['NMI'] = np.nan
                if mask.any():
                    y_true = self.true_labels[mask]
                    row['ARI'] = adjusted_rand_score(y_true, lab[mask])
                    row['NMI'] = normalized_mutual_info_score(y_true, lab[mask])
            if n_clusters >= 2:
                Xm, lm = self.X[mask], lab[mask]
                row['Silhouette'] = silhouette_score(Xm, lm, metric=self.metric)
                row['Calinski-Harabasz'] = calinski_harabasz_score(Xm, lm)
                if name in ('DBSCAN', 'HDBSCAN'):
                    row['DBCV'] = validity_index(
                        Xm.astype(np.float64, copy=False), lm, metric=self.metric)
            rows[name] = row
        self.results = (pd.DataFrame(rows).T
                        .sort_values('Silhouette', ascending=False, na_position='last')
                        .round(3))
        self.results[['Clusters', 'Noise (%)']] = (
            self.results[['Clusters', 'Noise (%)']].astype('int64')
        )
        return self.results

    def visualize(self, figsize_per_plot: Tuple[float, float] = (5, 4.5)
                  ) -> Tuple[Figure, NDArray[Any]]:
        '''
        Um gráfico de dispersão por método numa só figura, ordenado por silhueta
        (melhor primeiro). O ruído surge a cinzento; os centros do KMeans são
        marcados com 'x'. Devolve (fig, axes).
        '''
        res = self.evaluate()
        order = list(res.index)
        fig, axes = plt.subplots(
            1, len(order),
            figsize=(figsize_per_plot[0] * len(order), figsize_per_plot[1]))
        axes = np.atleast_1d(axes)
        n_max = max(len(set(l[l != -1])) for l in self.labels.values())
        cmap = plt.get_cmap('tab10' if n_max <= 10 else 'tab20')
        n_col = 10 if n_max <= 10 else 20

        ax: Axes
        for ax, name in zip(axes, order):
            lab = self.labels[name]
            noise = lab == -1
            ax.scatter(self.coords[noise, 0], self.coords[noise, 1],
                       c='lightgrey', s=12, label='Noise')
            for i, g in enumerate(sorted(set(lab[~noise]))):
                pts = self.coords[lab == g]
                ax.scatter(pts[:, 0], pts[:, 1], color=cmap(i % n_col), s=12)
            if name == 'KMeans' and self.coords.shape[1] == 2 and self.X.shape[1] == 2:
                c = self.models['KMeans'].cluster_centers_
                ax.scatter(c[:, 0], c[:, 1], c='k', marker='x', s=60)
            sil = res.loc[name, 'Silhouette']
            ax.set_title(f'{name} | silhouette = {sil:.2f}' if not np.isnan(sil)
                         else f'{name} | silhouette = n/a', fontsize=10.5)
            ax.set_xticks([]); ax.set_yticks([])
        fig.tight_layout()
        return fig, axes