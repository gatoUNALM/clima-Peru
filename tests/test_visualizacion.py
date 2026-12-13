
import unittest
import matplotlib

matplotlib.use("Agg")

from src.visualizacion import (
    cargar_datos,
    validar_datos,
    grafico_riesgo_ciudades,
    grafico_mapa_calor,
    grafico_riesgo_regiones,
    grafico_factores_riesgo,
    RESULTADOS_DIR
)


class TestVisualizacion(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.df_clima, cls.df_ciudad_hora, cls.df_region = (
            cargar_datos()
        )

    def test_carga_datos(self):
        self.assertFalse(self.df_clima.empty)
        self.assertFalse(self.df_ciudad_hora.empty)
        self.assertFalse(self.df_region.empty)

    def test_validacion_datos(self):
        validar_datos(
            self.df_clima,
            self.df_ciudad_hora,
            self.df_region
        )

    def test_rango_porcentajes(self):
        porcentajes = self.df_ciudad_hora["pct_horas_riesgo"]

        self.assertTrue(
            porcentajes.between(0, 100).all()
        )

    def test_grafico_ciudades(self):
        grafico_riesgo_ciudades(self.df_clima)

        self.assertTrue(
            (RESULTADOS_DIR / "riesgo_ciudades.png").exists()
        )

    def test_mapa_calor(self):
        grafico_mapa_calor(self.df_ciudad_hora)

        self.assertTrue(
            (RESULTADOS_DIR / "mapa_calor.png").exists()
        )

    def test_grafico_regiones(self):
        grafico_riesgo_regiones(self.df_region)

        self.assertTrue(
            (RESULTADOS_DIR / "riesgo_regiones.png").exists()
        )

    def test_factores_riesgo(self):
        grafico_factores_riesgo(self.df_clima)

        self.assertTrue(
            (RESULTADOS_DIR / "factores_riesgo.png").exists()
        )


if __name__ == "__main__":
    unittest.main()
