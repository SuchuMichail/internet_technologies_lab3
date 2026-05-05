class MongoDBRouter:
    """
    Маршрутизатор для направления моделей MongoDB в соответствующую БД.
    """

    # Список имён моделей, которые должны быть ТОЛЬКО в MongoDB
    MONGO_MODELS = ['mongoproduct', 'mongoorder', 'mongocategory', 'mongoorderitem']

    def db_for_read(self, model, **hints):
        if model._meta.model_name in self.MONGO_MODELS:
            return 'mongodb'
        return 'default'

    def db_for_write(self, model, **hints):
        if model._meta.model_name in self.MONGO_MODELS:
            return 'mongodb'
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        # Разрешаем связи только внутри одной БД
        obj1_mongo = obj1._meta.model_name in self.MONGO_MODELS
        obj2_mongo = obj2._meta.model_name in self.MONGO_MODELS

        if obj1_mongo and obj2_mongo:
            return True
        if not obj1_mongo and not obj2_mongo:
            return True
        return False

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Определяет, в какую БД записывать миграции для каждой модели.
        Использует model_name (строку) для надёжности.
        """
        # Если имя модели передано — проверяем по списку
        if model_name:
            if model_name in self.MONGO_MODELS:
                # MongoDB-модели идут только в mongodb
                return db == 'mongodb'
            else:
                # Обычные модели идут только в default
                return db == 'default'

        # Если имя модели не передано (например, для стандартных приложений)
        # Разрешаем миграции только в default
        return db == 'default'