from pathlib import Path
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "codigo"))

from factoria import DescubridorLibroExcel, Factoria
from servicios import ConsistencyValidator, DhondtService, PactometroService, ElectionAnalyticsService


class ServiceIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        workbook_path = DescubridorLibroExcel().discover(str(REPO_ROOT))
        cls.election = Factoria().load(workbook_path)
        cls.validator = ConsistencyValidator()
        cls.dhondt = DhondtService()
        cls.pactometro = PactometroService()
        cls.analytics = ElectionAnalyticsService()

    def test_validator_confirms_consistency(self):
        issues = self.validator.validate(self.election)
        self.assertEqual([], issues)

    def test_spain_matches_aggregate(self):
        self.assertEqual(
            self.election.nacion.votos_candidaturas_oficiales,
            self.election.fila_espana_oraculo.votos_candidaturas_oficiales,
        )
        self.assertEqual(self.election.nacion.escanos, 350)

    def test_zero_vote_results_are_excluded(self):
        almeria = self.election.buscar_circunscripcion("Almería")
        for resultado in almeria.iter_resultados():
            self.assertGreater(resultado.votos, 0)

    def test_dhondt_matches_all_circunscripciones(self):
        mismatches = []
        for circunscripcion in self.election.circunscripciones:
            ok, _ = self.dhondt.audit(circunscripcion)
            if not ok:
                mismatches.append(circunscripcion.nombre)
        self.assertEqual([], mismatches)

    def test_ceuta_y_melilla_single_seat_rule(self):
        ceuta = self.election.buscar_circunscripcion("Ceuta")
        melilla = self.election.buscar_circunscripcion("Melilla")
        ceuta_result = self.dhondt.repartir(ceuta)
        melilla_result = self.dhondt.repartir(melilla)
        self.assertEqual(1, sum(ceuta_result.values()))
        self.assertEqual(1, sum(melilla_result.values()))

    def test_pactometro_uses_national_aggregated_seats(self):
        total = self.pactometro.total_escanos(self.election, ["PP", "VOX"])
        self.assertEqual(170, total)
        suggestions = self.pactometro.suggest(self.election, ["PP", "VOX"], 176)
        self.assertTrue(len(suggestions) > 0)

    def test_analytics_exposes_provincias_baratas_helper(self):
        provincias = self.analytics.provincias_mas_baratas_por_ultimo_escano(self.election, self.dhondt, 5)
        self.assertEqual(5, len(provincias))
        self.assertTrue(all(isinstance(nombre, str) for nombre in provincias))


if __name__ == "__main__":
    unittest.main()
