import tables
import uuid

from simphony.cuds.abc_materials import ABCMaterials
from simphony.cuds.material import Material
from simphony.io.h5_cuds_items import H5CUDSItems

MATERIALS_CUDS_VERSION = 1


class _MaterialDescription(tables.IsDescription):
    uid = tables.StringCol(32, pos=0)
    description = tables.StringCol(pos=1)


class H5MaterialItems(H5CUDSItems):
    def __init__(self, root, name='materials'):
        super(H5MaterialItems, self).__init__(
            root, name=name, record=_MaterialDescription)

    def _populate(self, row, item):
        self._data[item.uid] = item.data

    def _retrieve(self, row):
        uid = uuid.UUID(hex=row['uid'], version=4)
        return Material(uid=uid,
                        description=row['description'],
                        data=self._data[uid])


class H5Materials(ABCMaterials):
    """Representation of a Materials that is mapped onto a HDF5 file.
    """
    def __init__(self, group):
        """
        Parameters
        ----------

        group:
            the HDF5 group where the object is exposed.
        """
        if group._v_attrs.cuds_version != MATERIALS_CUDS_VERSION:
            raise ValueError("Materials file layout has an incompatible "
                             "version")

        self._group = group
        self._materials = H5MaterialItems(group, 'materials')

    @property
    def name(self):
        """ The name of the materials entry.
        """
        return self._group._v_name

    @name.setter
    def name(self, value):
        self._group._f_rename(value)

    def add_material(self, material):
        uid = material.uid
        if uid is None:
            material.uid = uuid.uuid4()
            self._materials.add_unsafe(material)
        else:
            self._materials.add_safe(material)

    def remove_material(self, uid):
        del self._materials[uid]

    def update_material(self, material):
        self._materials.update_existing(material)

    def iter_materials(self, uids=None):
        if uids is None:
            return iter(self._materials)
        else:
            return self._materials.itersequence(uids)

    def get_material(self, uid):
        return self._materials[uid]
