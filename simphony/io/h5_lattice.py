from simphony.cuds.lattice import ABCLattice
from simphony.cuds.lattice import LatticeNode
from simphony.io.indexed_data_container_table import IndexedDataContainerTable
from simphony.io.data_container_description import NoUIDRecord
from simphony.core.data_container import DataContainer

import numpy as np


LATTICE_CUDS_VERSION = 1


class H5Lattice(ABCLattice):
    """ H5Lattice object to use H5CUDS lattices.

    """
    def __init__(self, group):
        """ Return a reference to existing lattice in a H5CUDS group.

        Parameters
        ----------
        group : HDF5 group in PyTables file
            reference to a group (folder) in PyTables file where the tables
            for lattice and data are located

        """
        ga = group._v_attrs
        if ga.cuds_version != LATTICE_CUDS_VERSION:
            raise ValueError("Lattice file layout has an incompatible version")

        self._group = group

        if hasattr(group,'lattice'):
            super(H5Lattice, self).__init__(ga.size, ga.origin,
                                            ga.a, ga.b, ga.c,
                                            ga.alpha, ga.beta, ga.gamma)

            self._table = IndexedDataContainerTable(group, 'lattice')
            self._data = IndexedDataContainerTable(group, 'data')

            self._type = ga.type

    def _create_new(self):
        """ Create a new lattice in H5CUDS file.

        """
        ga = self._group._v_attrs
        ga.cuds_version = LATTICE_CUDS_VERSION

        # If record not specified use NoUIDRecord in table initialization
        lattice = IndexedDataContainerTable(self._group, 'lattice',
                                            NoUIDRecord, np.prod(self._size))

        for i in xrange(np.prod(self._size)):
            lattice.append(DataContainer())

        ga.type = type
        ga.a = self._a
        ga.b = self._b
        ga.c = self._c
        ga.alpha = self._alpha
        ga.beta = self._beta
        ga.gamma = self._gamma
        ga.size = self._size
        ga.origin = self._origin

        IndexedDataContainerTable(self._group, 'data', NoUIDRecord, 1)

    def get_node(self, index):
        """ Get a copy of the node corresponding to the given index.

        Parameters
        ----------
        index : int[3]
            node index coordinate

        Returns
        -------
        A reference to a LatticeNode object

        """
        try:
            n = np.ravel_multi_index(index, self._size)
        except ValueError:
            raise IndexError('invalid index: {}'.format(index))
        return LatticeNode(index, self._table[n])

    def update_nodes(self, nodes):
        """ Updates H5Lattice data for a LatticeNode

        Parameters
        ----------
        nodes : iterable of LatticeNode objects
            reference to LatticeNode objects

        """
        # Find correct row for node
        for node in nodes:
            index = node.index
            try:
                n = np.ravel_multi_index(index, self._size)
            except ValueError:
                raise IndexError('invalid index: {}'.format(index))
            self._table[n] = node.data

    def iter_nodes(self, indices=None):
        """ Get an iterator over the LatticeNodes described by the ids.

        Parameters
        ----------
        indices : iterable set of int[3], optional
            node index coordinates

        Returns
        -------
        A generator for LatticeNode objects

        """
        if indices is None:
            for row_number, data in enumerate(self._table):
                index = np.unravel_index(row_number, self._size)
                yield LatticeNode(index, data)
        else:
            for index in indices:
                yield self.get_node(index)

    def get_coordinate(self, index):
        """ Get coordinate of the given index coordinate.

        Parameters
        ----------
        index : int[3]
            node index coordinate

        Returns
        -------
        float[3]

        """
        if self._type == 'Hexagonal':
            xorigin, yorigin, zorigin = self.origin
            xspace, yspace, zspace = self.base_vect
            x = xorigin + index[0] * xspace + 0.5 * xspace * index[1]
            y = yorigin + index[1] * yspace
            z = zorigin
            return x, y, z
        else:
            return self.origin + self.base_vect*np.array(index)

    @property
    def type(self):
        return self._type

    @property
    def base_vect(self):
        return self._base_vect

    @property
    def size(self):
        return self._size

    @property
    def origin(self):
        return self._origin

    @property
    def name(self):
        return self._group._v_name

    @name.setter
    def name(self, value):
        self._group._f_rename(value)

    @property
    def data(self):
        if len(self._data) == 1:
            return self._data[0]
        else:
            return DataContainer()

    @data.setter
    def data(self, value):
        if len(self._data) == 0:
            self._data.append(value)
        else:
            self._data[0] = value
