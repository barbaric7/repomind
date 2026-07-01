import os
import sys

from flask import Flask
from pathlib import Path


class UserService:

    def login(self, username: str) -> bool:
        return True


def logout() -> None:
    pass