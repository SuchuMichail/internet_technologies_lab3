from django.shortcuts import render, get_object_or_404, redirect
from django.core.cache import cache
from django.db.models import F
from .models import Product, Category, MongoProduct
from .forms import ProductForm  # ← добавьте этот импорт


def product_list(request):
    """Главная страница магазина."""
    popular_products = cache.get('popular_products')
    cache_status = "✅ из кеша"

    if not popular_products:
        products_qs = Product.objects.filter(
            is_available=True
        ).order_by('-views_count')[:10]

        popular_products = [
            {
                'id': p.id,
                'name': p.name,
                'slug': p.slug,
                'price': p.price,
                'views': p.views_count,
                'category': p.category.name
            } for p in products_qs
        ]
        cache.set('popular_products', popular_products, 3600)
        cache_status = "🔄 из MySQL (кеш обновлён)"

    all_products = Product.objects.filter(
        is_available=True
    ).select_related('category')[:20]

    context = {
        'popular_products': popular_products,
        'all_products': all_products,
        'cache_status': cache_status,
    }
    return render(request, 'store/product_list.html', context)


def product_detail(request, slug):
    """Страница товара."""
    product = get_object_or_404(
        Product.objects.select_related('category'),
        slug=slug,
        is_available=True
    )

    Product.objects.filter(pk=product.pk).update(
        views_count=F('views_count') + 1
    )
    product.refresh_from_db()

    related_mongo = MongoProduct.objects.filter(
        category__slug=product.category.slug
    ).exclude(slug=slug)[:4]

    context = {
        'product': product,
        'related_mongo': related_mongo,
    }
    return render(request, 'store/product_detail.html', context)



def product_add(request):
    """Добавление нового товара."""
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('store:product_list')
    else:
        form = ProductForm()

    return render(request, 'store/product_add.html', {'form': form})


def product_delete(request, slug):
    """Удаление товара."""
    product = get_object_or_404(Product, slug=slug)
    if request.method == 'POST':
        product.delete()
        return redirect('store:product_list')
    return render(request, 'store/product_delete.html', {'product': product})