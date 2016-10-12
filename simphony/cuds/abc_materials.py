from abc import ABCMeta, abstractmethod


class ABCMaterials(object):
    """Abstract base class for a lattice.

    Attributes
    ----------
    name : str
        name of lattice
    primitive_cell : PrimitiveCell
        primitive cell specifying the 3D Bravais lattice
    size : int[3]
        lattice dimensions
    origin : float[3]
        lattice origin
    data : DataContainer
        high level CUBA data assigned to lattice
    """
    __metaclass__ = ABCMeta

    @abstractmethod
    def add_material(self, material):
        """Add a material

        Parameters
        ----------
        material : Material
            the material to be added.

        Raises
        ------
        ValueError:
            If a material with the same uid already exists

        """

    @abstractmethod
    def remove_material(self, uid):
        """ Remove a material

        Parameters
        ----------
        uid: uuid.UUID
            the id of the material to be deleted

        Raises
        ------
        KeyError:
            If there is no material with the given uid

        """

    @abstractmethod
    def update_material(self, material):
        """ Update a material

        Parameters
        ----------
        material : Material
            the material to be updated.

        Raises
        ------
        ValueError:
            If a material with this uid does not exist

        """

    @abstractmethod
    def get_material(self, uid):
        """ Get the material

        Parameters
        ----------
        uid: uuid.UUID
            the id of the material to be retrieved.

        Returns
        -------
        material

        Raises
        ------
        KeyError:
            If there is no material with the given uid

        """

    @abstractmethod
    def iter_materials(self, uids=None):
        """ Returns an iterator over a subset or all of the materials.

        Parameters
        ----------
        uids : sequence of uids, optional
            uids of specific material to be iterated over. If uids is not
            given, then all materials will be iterated over.

        """

