import unittest

from simphony.cuds.materials import Materials
from simphony.testing.abc_check_materials import CheckMaterials


class TestMaterials(CheckMaterials, unittest.TestCase):
    """Test case for Materials class."""

    def container_factory(self, name):
        return Materials(name=name)


if __name__ == '__main__':
    unittest.main()
