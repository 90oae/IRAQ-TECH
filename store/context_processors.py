from .models import Category
def store_context(request):
    cart=request.session.get('cart',{})
    return {'cart_count':sum(cart.values()),'nav_categories':Category.objects.filter(is_active=True)[:8]}
