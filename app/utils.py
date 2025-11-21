

def default_key_builder(func, namespace, request, response, *args, **kwargs):
    path = request.url.path
    query = request.url.query
    return f"{namespace}:{path}?{query}"


def default_user_key_builder(func, namespace, request, response, *args, **kwargs):
    path = request.url.path
    query = request.url.query
    kwargs = kwargs['kwargs']
    if 'user' in kwargs:
        user_id = f"{kwargs['user'].id}"
    else:
        user_id = ''
    return f"{namespace}:{user_id}:{path}?{query}"
