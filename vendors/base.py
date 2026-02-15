from abc import ABC, abstractmethod

class WarrantyChecker(ABC):
    @abstractmethod
    def check_warranty(self, serial_number: str) -> dict:
        """
        Checks the warranty status for the given serial number.
        
        Args:
            serial_number (str): The serial number of the device.
            
        Returns:
            dict: A dictionary containing:
                - status (str): 'Active', 'Expired', 'Unknown'
                - end_date (str): The expiration date of the warranty (or None)
                - details (str): Additional details describing the warranty or errors.
                - url (str): URL checked.
        """
        pass
