import os
import tempfile
import shutil
import unittest
from functools import partial

import uuid
import tables

from simphony.cuds.material import Material
from simphony.io.h5_cuds import H5CUDS
from simphony.io.h5_materials import H5Materials
from simphony.core.cuba import CUBA
from simphony.core.data_container import DataContainer
from simphony.testing.utils import compare_materials


class TestH5MaterialsAddGetMaterial(unittest.TestCase):

    def container_factory(self):
        h5mat = H5Materials(self.handle._root.materials)

        data = DataContainer({CUBA.DENSITY: 1900,
                              CUBA.POISSON_RATIO: 0.35,
                              CUBA.YOUNG_MODULUS: 723000000})
        self.material_1 = Material(data=data, description="test material 1")
        h5mat.add_material(self.material_1)

        data = DataContainer({CUBA.DENSITY: 3100,
                              CUBA.POISSON_RATIO: 0.23,
                              CUBA.YOUNG_MODULUS: 250000000000})
        self.material_2 = Material(data=data, description="test material 2")
        h5mat.add_material(self.material_2)

        return h5mat

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.filename = os.path.join(self.temp_dir, 'test_file.cuds')
        self.addCleanup(self.cleanup)
        self.handle = H5CUDS.open(self.filename)
        self.container = self.container_factory()

        self.addTypeEqualityFunc(
            Material, partial(compare_materials, testcase=self))

    def cleanup(self):
        if os.path.exists(self.filename):
            self.handle.close()
        shutil.rmtree(self.temp_dir)

    def test_add_get_material(self):
        # given
        data = DataContainer({CUBA.DENSITY: 7900,
                              CUBA.POISSON_RATIO: 0.27,
                              CUBA.YOUNG_MODULUS: 340000000000})
        material = Material(data=data, description="another test material")

        self.container.add_material(material)

        # then
        stored = self.container.get_material(material.uid)
        self.assertEqual(stored, material)

        # can't get a non-existing material
        with self.assertRaises(KeyError):
            self.container.get_material(uuid.uuid4())

        # can't add an already existing material
        with self.assertRaises(ValueError):
            self.container.add_material(material)

    def test_add_material_too_long_description(self):
        # get supported description size
        table = self.container._materials._table
        supported_size = table.description.description.size

        long_txt = str([n for n in xrange(supported_size)]).strip('[]')
        material = Material(description=long_txt)

        with self.assertRaises(ValueError):
            self.container.add_material(material)

    def test_update_material(self):
        # given
        existing = self.container.get_material(self.material_1.uid)

        existing.data[CUBA.YOUNG_MODULUS] = 10000000000
        existing.description = "some other test material"
        modified = Material.from_material(existing)

        # when
        self.container.update_material(modified)

        # then
        retrieved = self.container.get_material(modified.uid)
        self.assertEqual(retrieved, modified)

        # can't update non-existing material
        with self.assertRaises(ValueError):
            modified.uid = uuid.uuid4()
            self.container.update_material(modified)

    def test_update_material_too_long_description(self):
        # get supported description size
        table = self.container._materials._table
        supported_size = table.description.description.size

        long_txt = str([n for n in xrange(supported_size)]).strip('[]')
        material = Material(description='')
        self.container.add_material(material)

        material.description = long_txt
        with self.assertRaises(ValueError):
            self.container.update_material(material)

    def test_remove_material(self):
        # when
        self.container.remove_material(self.material_2.uid)

        # can't get the removed material
        with self.assertRaises(KeyError):
            self.container.get_material(self.material_2.uid)

        # can't remove a material twice
        with self.assertRaises(KeyError):
            self.container.remove_material(self.material_2.uid)


class TestH5MaterialsIterMaterials(unittest.TestCase):

    def container_factory(self):
        h5mat = H5Materials(self.handle._root.materials)

        data = DataContainer({CUBA.DENSITY: 1900,
                              CUBA.POISSON_RATIO: 0.35,
                              CUBA.YOUNG_MODULUS: 723000000})

        self.iter_materials_dict = {}
        for i in xrange(5):
            iter_mat = Material(
                data=data, description="iter material "+str(i))
            self.iter_materials_dict[iter_mat.uid] = iter_mat
            h5mat.add_material(iter_mat)

        return h5mat

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.filename = os.path.join(self.temp_dir, 'test_file.cuds')
        self.addCleanup(self.cleanup)
        self.handle = H5CUDS.open(self.filename)
        self.container = self.container_factory()

        self.addTypeEqualityFunc(
            Material, partial(compare_materials, testcase=self))

    def cleanup(self):
        if os.path.exists(self.filename):
            self.handle.close()
        shutil.rmtree(self.temp_dir)

    def test_iter_materials_when_passing_uids(self):
        # when
        some_uids = self.iter_materials_dict.keys()[0:3]
        iterated_materials = [
            material for material in self.container.iter_materials(
                some_uids)]

        # check that all given uids are iterated on correct order
        for material, ref_uid in map(None, iterated_materials, some_uids):
            reference = self.container.get_material(ref_uid)
            self.assertEqual(material, reference)

    def test_iter_all_materials(self):
        # when
        iterated_materials = [
            material for material in self.container.iter_materials()]

        # then
        # The order of iteration is not important in this case.
        self.assertEqual(
            len(self.iter_materials_dict), len(iterated_materials))
        for material in iterated_materials:
            self.assertEqual(
                material, self.iter_materials_dict[material.uid])

    def test_exception_on_iter_materials_when_passing_wrong_uids(self):
        # given
        some_uids = self.iter_materials_dict.keys()[0:3]
        some_uids.append(uuid.uuid4())

        # then
        with self.assertRaises(KeyError):
            for material in self.container.iter_materials(some_uids):
                pass


class TestH5MaterialsVersions(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_version(self):
        filename = os.path.join(self.temp_dir, 'test_file.cuds')
        group_name = "dummy_component_name"
        with tables.open_file(filename, 'w') as handle:
            group = handle.create_group(handle.root, group_name)

            # given/when
            H5Materials(group)

            # then
            self.assertTrue(isinstance(group._v_attrs.cuds_version, int))

        # when
        with tables.open_file(filename, 'a') as handle:
            handle.get_node("/" + group_name)._v_attrs.cuds_version = -1

        # then
        with tables.open_file(filename, 'a') as handle:
            with self.assertRaises(ValueError):
                H5Materials(handle.get_node("/" + group_name))


if __name__ == '__main__':
    unittest.main()
