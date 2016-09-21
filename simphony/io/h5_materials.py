import tables
import uuid

from simphony.cuds.material import Material
from simphony.core.data_container import DataContainer
from simphony.io.data_container_table import DataContainerTable
from simphony.io.data_container_description import Data
from simphony.io.data_conversion import convert_from_file_type

MATERIALS_VERSION = 1
DESCRIPTION_STRING_SIZE = 256


class _MaterialDescription(tables.IsDescription):
    index = tables.StringCol(itemsize=32, pos=0)
    data = Data()
    mask = tables.BoolCol(pos=1, shape=(67,))
    description = tables.StringCol(itemsize=DESCRIPTION_STRING_SIZE)


class H5MaterialsItems(DataContainerTable):
    """ A proxy class to an HDF5 group node with serialised Materials.

    """

    def __init__(self, root):
        """ Create a proxy object for an HDF5 backed materials table.

        Parameters
        ----------
        root : tables.Group
            The root node where to add materials items and data tables.

        """
        super(H5MaterialsItems, self).__init__(
            root, name='materials', record=_MaterialDescription)

    def _retrieve(self, row):
        """ Return the Material from a table row instance.

        """
        cuba = self._position_to_cuba
        mask = row['mask']
        data = DataContainer({
            cuba[key]: convert_from_file_type(row['data'][key], cuba[key])
            for key, valid in enumerate(mask) if valid})
        uid = uuid.UUID(hex=row['index'], version=4)
        description = row['description']
        return Material(uid=uid, data=data, description=description)


class H5Materials(object):
    """ An HDF5 backed material container.

    """
    def __init__(self, group):
        """ Create a handle for HDF5 backed material container.

        Parameters
        ----------
        group : tables.Group
            Location of the materials table

        """
        if not ("cuds_version" in group._v_attrs):
            group._v_attrs.cuds_version = MATERIALS_VERSION
        else:
            if group._v_attrs.cuds_version != MATERIALS_VERSION:
                raise ValueError(
                    "H5Materials file layout has an incompatible version")

        self._group = group
        self._materials = H5MaterialsItems(group)

    def add_material(self, material):
        """ Add a material.

        Parameters
        ----------
        material : Material
            material to be added to the H5CUDS file

        Raises
        ------
        ValueError:
            If a material with the same uid already exists
            If material description string is too long, default 256

        """
        uid = material.uid
        table = self._materials._table
        for row in table.where(
                'index == value', condvars={'value': uid.hex}):
            raise ValueError(
                'Record (id={id}) already exists'.format(id=uid))
        else:
            if len(material.description) > DESCRIPTION_STRING_SIZE:
                raise ValueError(
                    'Material description too long >{size}'.format(
                        size=DESCRIPTION_STRING_SIZE))
            row = table.row
            row['index'] = uid.hex
            row['description'] = material.description
            self._materials._populate(row, material.data)
            row.append()
            table.flush()

    def get_material(self, uid):
        """ Get a material from the H5CUDS file

        Parameters
        ----------
        uid : uuid.UUID
            id of the material to be retrieved

        Returns
        -------
        material : Material

        Raises
        ------
        KeyError:
            If there is no material with the given uid

        """
        return Material.from_material(self._materials[uid])

    def remove_material(self, uid):
        """ Remove material from the H5CUDS file

        Parameters
        ----------
        uid : uuid.UUID
            id of the material to be removed

        Raises
        ------
        KeyError:
            If there is no material with the given uid

        """
        del self._materials[uid]

    def iter_materials(self, uids=None):
        """ Returns an iterator over a subset or all of the materials.

        Parameters
        ----------
        uids : sequence of uids, optional
            uids of specific material to be iterated over. If uids is not
            given, then all materials will be iterated over.

        Raises
        ------
        KeyError:
            If there is no material with the given uid

        """
        if uids is None:
            return iter(self._materials)
        else:
            return self._materials.itersequence(uids)

    def update_material(self, material):
        """ Updates data for existing material.

        Parameters
        ----------
        material : Material
            Material that is updated.

        Raises
        ------
        ValueError:
            If material does not exist in the file
            If material description string is too long, default 256

        """
        uid = material.uid
        table = self._materials._table
        for row in table.where(
                'index == value', condvars={'value': uid.hex}):
            if len(material.description) > DESCRIPTION_STRING_SIZE:
                raise ValueError(
                    'Material description too long >{size}'.format(
                        size=DESCRIPTION_STRING_SIZE))
            row['description'] = material.description
            self._materials._populate(row, material.data)
            row.update()
            row._flush_mod_rows()
            break
        else:
            raise ValueError(
                'Record (id={id}) does not exist'.format(id=uid))
