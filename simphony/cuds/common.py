def increment_keys_count(counting_dict, entity):
    """Utility function to do bookkeeping for the tracking dictionary for
    the keys that are used in the particle/bond keys. Changes counting_dict.

    Parameters
    ----------
    counting_dict: defaultdict
        A dictionary that tracks the number of times a given CUBA key is used.
    entity: Particle or Bond
        The entity to extract data from
    """
    for key in entity.data.keys():
        counting_dict[key] += 1


def decrement_keys_count(counting_dict, entity):
    """Utility function to do bookkeeping for the tracking dictionary for
    the keys that are used in the particle/bond keys. Changes counting_dict

    Parameters
    ----------
    counting_dict: defaultdict
        A dictionary that tracks the number of times a given CUBA key is used.
    entity: Particle or Bond
        The entity to extract data from
    """
    for key in entity.data.keys():
        counting_dict[key] -= 1
        if counting_dict[key] == 0:
            del counting_dict[key]
