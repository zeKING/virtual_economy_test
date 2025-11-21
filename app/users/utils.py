

def user_inventory_key_builder(func, namespace, request, response, *args, **kwargs):
    path = request.url.path
    query = request.url.query
    kwargs = kwargs['kwargs']
    user_id = kwargs['user_id']
    return f"{namespace}:{user_id}:{path}?{query}"
