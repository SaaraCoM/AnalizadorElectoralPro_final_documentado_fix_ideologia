from pathlib import Path
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "codigo"))

from factoria import DescubridorLibroExcel, Factoria


class RepositoryIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.repo_root = REPO_ROOT

    def test_discover_real_workbook(self):
        path = DescubridorLibroExcel().discover(str(self.repo_root))
        self.assertIsNotNone(path)
        self.assertTrue(path.endswith("PROV_02_202307_1.xlsx"))

    def test_load_election_structure(self):
        workbook_path = DescubridorLibroExcel().discover(str(self.repo_root))
        election = Factoria().load(workbook_path)
        self.assertEqual(52, election.total_circunscripciones_reales())
        self.assertEqual(59, len(election.partidos))
        self.assertIsNotNone(election.fila_espana_oraculo)
        self.assertEqual("España", election.fila_espana_oraculo.nombre)
        self.assertEqual(19, len(election.nacion.comunidades))


if __name__ == "__main__":
    unittest.main()
