from locust import HttpUser, task, between, SequentialTaskSet
from requests import Session

# Classe qui définit le comportement d'un utilisateur
class UserBehavior(SequentialTaskSet):

    def on_start(self):
        """Appelée lorsqu'un nouvel utilisateur est créé."""
        self.cnib = "B00876543"
        self.password = "francais"
        self.account_number = "ACC000017"
        
        connexion_data = {
            "login_cnib": self.cnib,
            "login_account_number": self.account_number,
            "login_password": self.password
        }
        
        self.client.post("/conexion", data=connexion_data)

    @task
    def deposit(self):
        self.client.post("/deposit", data={
            "amount": 100,
            "cnib": self.cnib,
            "code": 1234,
            "source": "locust"
        })

    @task
    def transfert(self):
        self.client.post("/transfert", data={
            "amount": 50,
            "receiver_account_number": "ACC000015",
            "cnib": self.cnib,
            "code": 1234
        })

class WebsiteUser(HttpUser):
    tasks = [UserBehavior]
    wait_time = between(1, 5) 
    host = "http://127.0.0.1:5000"
    #locust -f locustfile.py --headless --users 10 --spawn-rate 1 --run-time 5m --host http://127.0.0.1:5000
    