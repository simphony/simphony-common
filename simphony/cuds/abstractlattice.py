from abc import ABCMeta, abstractmethod
import numpy as np


class ABCLattice(object):
    """Abstract base class for a lattice.

    Attributes
    ----------
    name : str
        name of lattice
    type : integer
        type of lattice, based on enumarated list of lattice types
    primitive_vectors : tuple of 3 x float[3]
        primitive vectors of the lattice
    size : int[3]
        lattice dimensions
    origin : float[3]
        lattice origin
    data : DataContainer
        high level CUBA data assigned to lattice

    """
    __metaclass__ = ABCMeta

    def __init__(self, size, origin, a, b, c, alpha, beta, gamma):
        """
        Sets lattice constants a,b,c and angles between primitive vectors
        """
        self._size = size
        self._origin = origin
        self._a = a
        self._b = b
        self._c = c
        self._alpha = alpha
        self._beta = beta
        self._gamma = gamma
        self._set_primitive_vectors()
        return self

    def _set_primitive_vectors(self):
        """
        Calculates primitive vectors based on the lattice constants and angles. Set the type as
        TRICLINIC_3D (default).
        """
        bcosg = self._b * np.cos(np.radians(self._gamma))
        bsing = self._b * np.sin(np.radians(self._gamma))
        ccosb = self._c * np.cos(np.radians(self._beta))
        ccosa = self._c * np.cos(np.radians(self._alpha))
        p1 = (self._a, 0, 0)
        p2 = (bcosg, bsing, 0)
        p3 = (ccosb, (self._b*ccosa-bcosg*ccosb) / bsing,
              np.sqrt(np.power(self._c,2) - (np.power(ccosb,2) +
              np.power((self._b*ccosa-bcosg*ccosb) / bsing,2))))
        self._primitive_vectors = (p1, p2, p3)
        self._type = 13#TRICLINIC_3D #default behaviour

    def create_cubic_3d(self, size, origin, a):
        """
        Sets lattice constants and angles to correspond to a cubic lattice and sets the type as
        CUBIC_3D.
        """
        lattice = super(self.__class__, self).__init__(size, origin, a, a, a,
                                                 90, 90, 90)
        lattice._type = 0#CUBIC_3D
        lattice._create_new()
        return lattice


    @abstractmethod
    def get_node(self, index):
        """Get the lattice node corresponding to the given index.

        Parameters
        ----------
        index : int[3]
            node index coordinate

        Returns
        -------
        node : LatticeNode

        """

    @abstractmethod
    def update_nodes(self, nodes):
        """Update the corresponding lattice nodes.

        Parameters
        ----------
        nodes : iterator of LatticeNodes

        """

    @abstractmethod
    def iter_nodes(self, indices=None):
        """Get an iterator over the LatticeNodes described by the indices.

        Parameters
        ----------
        indices : iterable set of int[3], optional
            When indices (i.e. node index coordinates) are provided, then nodes
            are returned in the same order of the provided indices. If indices
            is None, there is no restriction on the order the nodes that are
            returned.

        Returns
        -------
        iterator:
            An iterator over LatticeNode objects

        """

    @abstractmethod
    def get_coordinate(self, index):
        """Get coordinate of the given index coordinate.

        Parameters
        ----------
        index : int[3]
            node index coordinate

        Returns
        -------
        coordinates : float[3]

        """
