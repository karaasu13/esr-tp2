"""Regressão do ensaio de 11/12: um nó com dois fluxos do mesmo servidor (vídeo 0 e vídeo 1)
deixa de receber do pai. A troca de pai é por servidor, por isso mexe nos dois fluxos; o segundo
fluxo não pode, na mesma volta do _vigiar_video, culpar logo o pai novo."""
import unittest

from ott import __main__ as ott_main
from ott.__main__ import NoOTT

S1, PAI_VELHO, PAI_NOVO, OUTRO = 17, 20, 13, 15


class _Rotas:
    def __init__(self, no):
        self.no = no
        self.chamadas = []

    def pai_sem_video(self, srv, segundos):
        self.chamadas.append((srv, self.no.pai[srv]))
        novo = PAI_NOVO if self.no.pai[srv] == PAI_VELHO else OUTRO
        self.no.mudar_pai(srv, novo)


class _No:
    """Só o que o _vigiar_video usa, com a troca de pai a fazer o mesmo que o definir_pai."""

    def __init__(self, agora):
        self.agora = agora
        self.pai = {S1: PAI_VELHO}
        self.fluxos = [(S1, 0), (S1, 1)]
        self._ultimo_video = {f: agora - 1.0 for f in self.fluxos}  # 1 s sem vídeo
        self._pai_novo_desde = {}
        self._teve_video = set(self.fluxos)
        self.rotas = _Rotas(self)

    def _ativo(self, fluxo):
        return True

    def _pai(self, fluxo):
        return self.pai[fluxo[0]]

    def mudar_pai(self, srv, novo):
        self.pai[srv] = novo
        for f in self.fluxos:
            if f[0] == srv:
                self._ultimo_video.pop(f, None)
                self._pai_novo_desde[f] = self.agora


class VigiarVideo(unittest.TestCase):
    def test_segundo_fluxo_nao_culpa_o_pai_novo(self):
        no = _No(agora=100.0)
        NoOTT._vigiar_video(no, 100.0)
        self.assertEqual(no.rotas.chamadas, [(S1, PAI_VELHO)])
        self.assertEqual(no.pai[S1], PAI_NOVO)

    def test_pai_novo_que_nao_envia_e_trocado_uma_vez(self):
        no = _No(agora=100.0)
        NoOTT._vigiar_video(no, 100.0)
        no.agora = 100.0 + ott_main.PRAZO_PAI_NOVO + 0.1
        NoOTT._vigiar_video(no, no.agora)
        self.assertEqual(no.rotas.chamadas, [(S1, PAI_VELHO), (S1, PAI_NOVO)])
        self.assertEqual(no.pai[S1], OUTRO)


if __name__ == "__main__":
    unittest.main()
