
import logging

# Configure application logging
logging.basicConfig(
    filename="employee_management.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("employee_management")
