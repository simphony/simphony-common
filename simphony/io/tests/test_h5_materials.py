import os
import tempfile
import unittest

import shutil

from simphony.cuds.materials import Materials
from simphony.io.h5_cuds import H5CUDS
from simphony.testing.abc_check_materials import CheckMaterials


class TestH5Materials(CheckMaterials, unittest.TestCase):
    def container_factory(self, name):
        self.handle.add_dataset(Materials(name=name))
        return self.handle.get_dataset(name)

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.filename = os.path.join(self.temp_dir, 'test_file.cuds')
        self.addCleanup(self.cleanup)
        self.handle = H5CUDS.open(self.filename)
        CheckMaterials.setUp(self)

    def cleanup(self):
        if os.path.exists(self.filename):
            self.handle.close()
        shutil.rmtree(self.temp_dir)
