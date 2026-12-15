import unittest
from unittest.mock import patch

from database.save_records import save_farmer_details, save_farmer_record


class SaveFarmerRecordsTests(unittest.TestCase):
    def setUp(self):
        self.cursor = unittest.mock.Mock()
        self.connection = unittest.mock.Mock()
        self.connection.cursor.return_value = self.cursor

    @patch("database.save_records.create_connection")
    def test_saves_farmer_details_without_measurements(self, create_connection):
        self.cursor.fetchone.return_value = None
        self.cursor.lastrowid = 12
        create_connection.return_value = self.connection

        self.assertTrue(save_farmer_details("Asha Das", "Village A"))

        self.cursor.execute.assert_any_call(
            "INSERT INTO farmers (farmer_name,location,land_area) VALUES (%s,%s,NULL)",
            ("Asha Das", "Village A")
        )
        self.connection.commit.assert_called_once_with()

    @patch("database.save_records.create_connection")
    def test_saves_recommendation_for_farmer_without_land_area(self, create_connection):
        self.cursor.fetchone.side_effect = [None, None]
        self.cursor.lastrowid = 12
        create_connection.return_value = self.connection

        self.assertTrue(save_farmer_record(
            farmer_name="Asha Das",
            location="Village A",
            nitrogen=90,
            phosphorus=42,
            potassium=43,
            temperature=20,
            humidity=82,
            ph=6.5,
            rainfall=200,
            recommended_crop="rice"
        ))

        self.cursor.execute.assert_any_call(
            "INSERT INTO farmers (farmer_name,location,land_area) VALUES (%s,%s,NULL)",
            ("Asha Das", "Village A")
        )
        self.connection.commit.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
