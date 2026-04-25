class ServiceLocator:

    _services = {}

    @staticmethod
    def register_service(service_name, service_instance):
 
        ServiceLocator._services[service_name] = service_instance
        print(f"[ServiceLocator] Registered: {service_name}")

    @staticmethod
    def get_service(service_name):

        service = ServiceLocator._services.get(service_name)
        if not service:
            raise Exception(f"[ServiceLocator] Service '{service_name}' not found!")
        return service