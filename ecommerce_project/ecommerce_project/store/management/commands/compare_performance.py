import time
import random
from django.core.management.base import BaseCommand
from store.models import Category, Product, MongoProduct


class Command(BaseCommand):
    help = 'Сравнение производительности MySQL и MongoDB'

    def handle(self, *args, **options):
        self.stdout.write("=" * 60)
        self.stdout.write("СРАВНЕНИЕ ПРОИЗВОДИТЕЛЬНОСТИ MySQL vs MongoDB")
        self.stdout.write("=" * 60)

        # Подготовка: создаём категорию в MySQL
        cat, _ = Category.objects.get_or_create(
            name='Test Category',
            slug='test-cat'
        )

        # Количество записей для теста
        N = 500
        test_name = f"Performance Test {random.randint(1000, 9999)}"

        # ============================================
        # ТЕСТ 1: ВСТАВКА (CREATE)
        # ============================================
        self.stdout.write("\n📝 ТЕСТ ВСТАВКИ:")

        # MySQL вставка
        Product.objects.filter(name__startswith="Perf Test MySQL").delete()
        start = time.time()
        products_mysql = [
            Product(
                category=cat,
                name=f"Perf Test MySQL {i}",
                slug=f"perf-test-mysql-{i}-{random.randint(1000, 9999)}",
                price=random.uniform(10, 1000),
                stock=random.randint(1, 100)
            ) for i in range(N)
        ]
        Product.objects.bulk_create(products_mysql)
        mysql_insert_time = time.time() - start
        self.stdout.write(f"  MySQL  (bulk_create {N} записей): {mysql_insert_time:.4f} сек")

        # MongoDB вставка
        MongoProduct.objects.filter(name__startswith="Perf Test Mongo").delete()
        start = time.time()
        mongo_products = [
            MongoProduct(
                name=f"Perf Test Mongo {i}",
                slug=f"perf-test-mongo-{i}-{random.randint(1000, 9999)}",
                price=random.uniform(10, 1000),
                stock=random.randint(1, 100),
                category={"name": "Test", "slug": "test"}
            ) for i in range(N)
        ]
        MongoProduct.objects.bulk_create(mongo_products)
        mongo_insert_time = time.time() - start
        self.stdout.write(f"  MongoDB (bulk_create {N} записей): {mongo_insert_time:.4f} сек")

        # ============================================
        # ТЕСТ 2: ЧТЕНИЕ (READ)
        # ============================================
        self.stdout.write("\n📖 ТЕСТ ЧТЕНИЯ:")

        # MySQL чтение с JOIN
        start = time.time()
        mysql_products = list(
            Product.objects.filter(name__startswith="Perf Test MySQL")
            .select_related('category')[:100]
        )
        mysql_read_time = time.time() - start
        self.stdout.write(f"  MySQL  (чтение 100 записей с JOIN): {mysql_read_time:.4f} сек")

        # MongoDB чтение (без JOIN, категория уже внутри)
        start = time.time()
        mongo_products = list(
            MongoProduct.objects.filter(name__startswith="Perf Test Mongo")[:100]
        )
        mongo_read_time = time.time() - start
        self.stdout.write(f"  MongoDB (чтение 100 записей): {mongo_read_time:.4f} сек")

        # ============================================
        # ТЕСТ 3: ОБНОВЛЕНИЕ (UPDATE)
        # ============================================
        self.stdout.write("\n🔄 ТЕСТ ОБНОВЛЕНИЯ:")

        # MySQL обновление
        start = time.time()
        Product.objects.filter(name__startswith="Perf Test MySQL").update(price=99.99)
        mysql_update_time = time.time() - start
        self.stdout.write(f"  MySQL  (обновление {N} записей): {mysql_update_time:.4f} сек")

        # MongoDB обновление
        start = time.time()
        MongoProduct.objects.filter(name__startswith="Perf Test Mongo").update(price=99.99)
        mongo_update_time = time.time() - start
        self.stdout.write(f"  MongoDB (обновление {N} записей): {mongo_update_time:.4f} сек")

        # ============================================
        # ТЕСТ 4: УДАЛЕНИЕ (DELETE)
        # ============================================
        self.stdout.write("\n🗑️  ТЕСТ УДАЛЕНИЯ:")

        # MySQL удаление
        start = time.time()
        Product.objects.filter(name__startswith="Perf Test MySQL").delete()
        mysql_delete_time = time.time() - start
        self.stdout.write(f"  MySQL  (удаление {N} записей): {mysql_delete_time:.4f} сек")

        # MongoDB удаление
        start = time.time()
        MongoProduct.objects.filter(name__startswith="Perf Test Mongo").delete()
        mongo_delete_time = time.time() - start
        self.stdout.write(f"  MongoDB (удаление {N} записей): {mongo_delete_time:.4f} сек")

        # ============================================
        # ИТОГИ
        # ============================================
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write("📊 ИТОГОВАЯ ТАБЛИЦА СРАВНЕНИЯ:")
        self.stdout.write("=" * 60)
        self.stdout.write(f"  {'Операция':<15} | {'MySQL':<12} | {'MongoDB':<12}")
        self.stdout.write(f"  {'-' * 15}-+-{'-' * 12}-+-{'-' * 12}")
        self.stdout.write(f"  {'Вставка':<15} | {mysql_insert_time:<12.4f} | {mongo_insert_time:<12.4f}")
        self.stdout.write(f"  {'Чтение':<15} | {mysql_read_time:<12.4f} | {mongo_read_time:<12.4f}")
        self.stdout.write(f"  {'Обновление':<15} | {mysql_update_time:<12.4f} | {mongo_update_time:<12.4f}")
        self.stdout.write(f"  {'Удаление':<15} | {mysql_delete_time:<12.4f} | {mongo_delete_time:<12.4f}")
        self.stdout.write("=" * 60)

        # Выводы
        self.stdout.write("\n💡 ВЫВОДЫ:")
        self.stdout.write("  1. MongoDB обычно быстрее на вставку (нет проверок внешних ключей).")
        self.stdout.write("  2. MongoDB быстрее на чтение связанных данных (денормализация).")
        self.stdout.write("  3. MySQL лучше для сложных запросов с JOIN и транзакций.")
        self.stdout.write("  4. Выбор БД зависит от структуры данных и паттернов доступа.")