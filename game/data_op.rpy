init -100 python:
    import collections.abc
    import json

    def decode(d):
        """
        Decodes JSON data to Python native types (compatible with Ren'Py 8 / Python 3
        and both builtin dict/list and Ren'Py revertable containers).
        """

        def correct(j):
            if isinstance(j, str):
                if j == "True":
                    return True
                elif j == "False":
                    return False
                elif j == "None":
                    return None
                elif j.isdigit() or (j.startswith("-") and j[1:].isdigit()):
                    return int(j)
                else:
                    try:
                        return float(j)
                    except ValueError:
                        return j
            return j

        if isinstance(d, collections.abc.MutableSequence):
            for idx, elem in enumerate(d):
                if isinstance(elem, (collections.abc.MutableMapping, collections.abc.MutableSequence)):
                    decode(elem)
                else:
                    d[idx] = correct(elem)
            return d

        if isinstance(d, collections.abc.MutableMapping):
            for key, val in list(d.items()):
                if isinstance(val, (collections.abc.MutableMapping, collections.abc.MutableSequence)):
                    decode(val)
                else:
                    d[key] = correct(val)
            return d

        return correct(d)

    def load(filepath, filename):
        try:
            data = decode(json.load(renpy.file("data/{}/{}.json".format(filepath, filename))))
        except IOError:
            return None

        return data

    def load_config(filename="config"):
        try:
            data = decode(json.load(renpy.file("data/{}.json".format(filename))))
        except IOError:
            return {
                "enable_hints": True,
                "default_hints_show": False,
                "enable_class_room": True,
                "set_class_room_id": "",
                "daily_money_use": 50,
                "starting_money": 5000
            }

        return data
