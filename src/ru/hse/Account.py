import random
from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login):
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self.active_session = None

        r = random.SystemRandom(hash(login))
        self._private_key = []
        for _ in range(256):
            self._private_key.append(f"{r.getrandbits(64)} {r.random()}")

    def get_login(self) -> str:
        return self.login

    def get_active_session(self):
        return self.active_session

    def withdraw(self, amount):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, self.active_session, amount)
        match response.code:
            case OperationResponse.CONNECTION_ERROR:
                return OperationResponse.CONNECTION_ERROR_RESPONSE
            case OperationResponse.INCORRECT_SESSION:
                return OperationResponse.INCORRECT_SESSION_RESPONSE
            case OperationResponse.NOT_LOGGED:
                return OperationResponse.NOT_LOGGED_RESPONSE
            case OperationResponse.UNDEFINED_ERROR:
                return response

        if isinstance(response.body, float):
            match response.code:
                case OperationResponse.NO_MONEY:
                    return OperationResponse(OperationResponse.NO_MONEY, response.body)
                case OperationResponse.SUCCEED:
                    return OperationResponse(OperationResponse.SUCCEED, response.body)

        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def deposit(self, amount):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(self.login, self.active_session, amount)
        if response.code == OperationResponse.CONNECTION_ERROR:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        elif response.code == OperationResponse.NOT_LOGGED:
            return OperationResponse.NOT_LOGGED_RESPONSE
        elif response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        elif response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return OperationResponse(OperationResponse.SUCCEED, response.body)

        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def get_balance(self):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)
        match response.code:
            case OperationResponse.CONNECTION_ERROR:
                return OperationResponse.CONNECTION_ERROR_RESPONSE
            case OperationResponse.NOT_LOGGED:
                return OperationResponse.NOT_LOGGED_RESPONSE
            case OperationResponse.INCORRECT_SESSION:
                return OperationResponse(OperationResponse.INCORRECT_SESSION)
            case OperationResponse.UNDEFINED_ERROR:
                return response
        if response.code == OperationResponse.SUCCEED and isinstance(
            response.body, float
        ):
            return OperationResponse(OperationResponse.SUCCEED, response.body)

        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data):
        self.storage = accounts_data
