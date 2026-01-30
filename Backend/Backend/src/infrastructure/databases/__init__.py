from infrastructure.databases.factory_database import FactoryDatabase

from infrastructure.databases.base import Base
from .sql_server import get_db_connection

# Import các model
from infrastructure.models import (
    course_register_model, 
    todo_model, 
    user_model, 
    course_model, 
    consultant_model, 
    appointment_model, 
    program_model, 
    feedback_model,
    survey_model
)

# Import các module con
from infrastructure.models.auth import auth_user_model, auth_role_model, auth_funtion_model
from infrastructure.models.sell import sell_customer_model, sell_product_model, sell_invoice_model
from infrastructure.models.pay import pay_tran_model

def init_db(app):
    # Dùng MSSQL (hoặc POSTGRES tùy config của bạn)
    FactoryDatabase.get_database('MSSQL').init_database(app)