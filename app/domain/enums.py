from enum import Enum
class Status(str,Enum):
    New='New'; InProgress='InProgress'; Archived='Archived'
class Priority(str,Enum):
    Low='Low'; Normal='Normal'; High='High'; Urgent='Urgent'
