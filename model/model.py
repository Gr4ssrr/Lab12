import networkx as nx
from database.dao import DAO

FATTORI_STRADA = {"autostrada": 1, "statale": 1.5, "sterrata": 2}


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G = nx.Graph()
        self._magazzini = {}
        self._cammino_migliore = []
        self._peso_migliore = float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO
        self.G.clear()
        self._magazzini = {m.id: m for m in DAO.get_magazzini()}
        for rotta in DAO.get_rotte(year):
            peso = float(rotta.distanza) * FATTORI_STRADA[rotta.tipo_strada]
            self.G.add_edge(self._magazzini[rotta.id_magazzino1],
                            self._magazzini[rotta.id_magazzino2],
                            weight=peso)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO
        pesi = [peso for _, _, peso in self.G.edges(data="weight")]
        if not pesi:
            return None, None
        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO
        minori = 0
        maggiori = 0
        for _, _, peso in self.G.edges(data="weight"):
            if peso < soglia:
                minori += 1
            elif peso > soglia:
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
    def _grafo_sopra_soglia(self, soglia):
        filtrato = nx.Graph()
        for u, v, peso in self.G.edges(data="weight"):
            if peso > soglia:
                filtrato.add_edge(u, v, weight=peso)
        return filtrato

    def cammino_minimo_networkx(self, soglia):
        filtrato = self._grafo_sopra_soglia(soglia)
        migliore = []
        peso_migliore = float("inf")
        for partenza in filtrato:
            senza_partenza = nx.restricted_view(filtrato, [partenza], [])
            for secondo in filtrato[partenza]:
                pesi, cammini = nx.single_source_dijkstra(senza_partenza, secondo)
                for arrivo in cammini:
                    if arrivo == secondo:
                        continue
                    peso = filtrato[partenza][secondo]["weight"] + pesi[arrivo]
                    if peso < peso_migliore:
                        peso_migliore = peso
                        migliore = [partenza] + cammini[arrivo]
        return self._archi_del_cammino(migliore)

    def cammino_minimo_ricorsivo(self, soglia):
        filtrato = self._grafo_sopra_soglia(soglia)
        self._cammino_migliore = []
        self._peso_migliore = float("inf")
        for nodo in sorted(filtrato, key=lambda m: m.id):
            self._ricorsione(filtrato, [nodo], 0)
        return self._archi_del_cammino(self._cammino_migliore)

    def _ricorsione(self, grafo, parziale, peso):
        if len(parziale) >= 3:
            if peso < self._peso_migliore:
                self._peso_migliore = peso
                self._cammino_migliore = list(parziale)
            return

        ultimo = parziale[-1]
        for vicino in grafo[ultimo]:
            nuovo_peso = peso + grafo[ultimo][vicino]["weight"]
            if vicino not in parziale and nuovo_peso < self._peso_migliore:
                parziale.append(vicino)
                self._ricorsione(grafo, parziale, nuovo_peso)
                parziale.pop()

    def _archi_del_cammino(self, cammino):
        return [(u, v, self.G[u][v]["weight"]) for u, v in zip(cammino, cammino[1:])]
