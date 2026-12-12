def get_user(items, index):
    # Bug: index is not validated; callers can pass negative values and silently get the last item.
    return items[index]
