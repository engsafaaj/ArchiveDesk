from loguru import logger
class AuditService:
    def record(self, action:str, **kwargs): logger.info(f"AUDIT {action} | {kwargs}")
