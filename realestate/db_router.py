class RealEstateRouter:
    def db_for_read(self, model, **hints):
        if model._meta.app_label == 'realestate':
            return 'realestate'
        return 'default'

    def db_for_write(self, model, **hints):
        if model._meta.app_label == 'realestate':
            return 'realestate'
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if app_label == 'realestate':
            return db == 'realestate'
        return db == 'default'


# class RealEstateRouter:
#     def db_for_read(self, model, **hints):
#         if model._meta.app_label == 'realestate':
#             return 'realestate'
#         return None

#     def db_for_write(self, model, **hints):
#         if model._meta.app_label == 'realestate':
#             return 'realestate'
#         return None

#     def allow_relation(self, obj1, obj2, **hints):
#         return True

#     def allow_migrate(self, db, app_label, model_name=None, **hints):
#         # Prevent Django from migrating manual tables
#         if app_label == 'realestate':
#             return False
#         return None