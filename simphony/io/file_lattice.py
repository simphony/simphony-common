from simphony.core.cuba import CUBA
from simphony.cuds.lattice import MetaLattice
from simphony.cuds.lattice import LatticeNode
from simphony.io.indexed_data_container_table import IndexedDataContainerTable
from simphony.io.data_container_description import NoUIDRecord
from simphony.core.data_container import DataContainer

import numpy as np


class FileLattice(MetaLattice):
    """
    FileLattice object to use in file lattices.

    Attributes
    ----------
    file : CudsFile
        reference to PyTables file where the lattice is or will be located
    name : str
        name of the lattice
    type : string
        Bravais lattice type (should agree with the _base_vect below).
    base_vect : D x float
        defines a Bravais lattice (an alternative for primitive vectors).
    size : D x size
        number of lattice nodes (in the direction of each axis).
    origin : D x float
        origin of lattice
    record : tables.IsDescription
        A class that describes column types for PyTables table.

    Returns
    ----------
    FileLattice
        The lattice newly added to the file or existing in the file.

    """
    def __init__(self, file, name, type, base_vect, size, origin,
                 record=None):
        # Construct a default FileLattice
        super(FileLattice, self).__init__(
            name, type, base_vect, size, origin)
        self._file = file._file
        self._group = file._file.root.lattice
        self._record = record

        # If Lattice not in file, create a lattice
        if self.name not in self._file.root.lattice:
            if self._record is None:
                # If record not specified use NoUIDRecord
                self._record = NoUIDRecord
            self._table = IndexedDataContainerTable(
                self._group, name, self._record, np.prod(self._size))
            for i in xrange(np.prod(self._size)):
                self._table.append(DataContainer())

            # Set table attributes
            lattice = self._group._f_getChild(self.name)
            lattice.attrs.type = self._type
            lattice.attrs.base_vect = self._base_vect
            lattice.attrs.size = self._size
            lattice.attrs.origin = self._origin

        # If Lattice already in file, return a reference
        else:
            self._table = IndexedDataContainerTable(self._group, self.name)
            lattice = self._group._f_getChild(self.name)
            self._type = lattice.attrs.type
            self._base_vect = lattice.attrs.base_vect
            self._size = lattice.attrs.size
            self._origin = lattice.attrs.origin

    def get_node(self, index):
        """Get a copy of the node corresponding to the given index.

        Parameters:
        -----------
        index: tuple of D x int (node index coordinate)

        Returns:
        -----------
        A reference to a LatticeNode object

        """
        n = self._get_row_number(index)
        dcs = {}
        colnum = 0
        for column in xrange(self._table._table.description.mask.shape[0]):
            if self._table._table[n][0][column]:
                data = self._table._table.description.data
                key = eval(CUBA.__name__+'.'+data._v_names[colnum].upper())
                dcs[key] = self._table[n][key]
            colnum += 1
        return LatticeNode(index, dcs)

    def update_node(self, node, keywords=None):
        """ Updates FileLattice data for a LatticeNode

        Parameters:
            node : LatticeNode
                reference to LatticeNode object
            keywords : list, optional
                List of CUBA-keywords that are updated. If empty list
                then all DC's are from the node

        """
        # Find correct row for node
        n = self._get_row_number(node.index)
        colnms = self._table._table.description.data._v_names
        if keywords is None:
            # Update all table columns that are defined for node
            ckeys = list({eval(CUBA.__name__+'.'+k.upper()) for k in colnms} &
                         set(node.data.keys()))
        else:
            # Add only CUBA-keys that are listed in keywords and in Cudsfile
            ckeys = list({eval(CUBA.__name__+'.'+k.upper()) for k in colnms} &
                         set(keywords) & set(node.data.keys()))
        self._table[n] = DataContainer({k: node.data[k] for k in ckeys})

    def iter_nodes(self, indices=None):
        """Get an iterator over the LatticeNodes described by the ids.

        Parameters:
        -----------
        indices: iterable set of D x int, optional
            node index coordinates

        Returns:
        -----------
        A generator for LatticeNode objects

        """
        if indices is None:
            for row in np.ndenumerate(self._table):
                index = self._get_index(row[0])
                yield self.get_node(index)
        else:
            for index in indices:
                yield self.get_node(index)

    def get_coordinate(self, index):
        """Get coordinate of the given index coordinate.

        Parameters:
        -----------
        index: D x int (node index coordinate)

        Returns:
        -----------
        D x float

        """
        return self._origin + self._base_vect*np.array(index)

    def _get_index(self, n):
        """ Return ND index of row n, where N is the dimension of the lattice
        Parameters:
            n : int
                Row number
        Returns:
            I : tuple of int16
                tuple of D x int16 corresponding to row n index

        """
        S = self._size
        Q = np.zeros(len(S), np.int64)
        I = np.zeros(len(S), np.int16)

        Q[len(S) - 1] = 1
        for i in range(-len(S) + 2, 1):
            Q[-i] = Q[-i + 1] * S[-i + 1]

        I[0] = int(n / Q[0])
        for i in range(1, len(S)):
            I[i] = int((n - np.dot(I, Q)) / Q[i])
        return tuple(I)

    def _get_row_number(self, index):
        """ Get row number from table for node with indices 'index'
        Parameters:
            index : tuple of D x int
                Index of the LatticeNode
        Returns:
            n : int
                Row number

        """
        if len(self._size) == 3:
            n = np.dot(index, [self._size[1] * self._size[2],
                               self._size[2], 1])
            return n
        else:
            n = np.dot(index, [self._size[1], 1])
            return n
