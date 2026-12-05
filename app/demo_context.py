from dataclasses import dataclass

# here we will define a Principal class that represents the user making the request. The Principal class will have attributes for the subject (user id), tenant (workspace id), groups (list of groups the user belongs to), and admin (boolean indicating if the user is an admin). We will also define a function principal() that returns a Principal object with default values for demo purposes. In a real application, this function would extract the principal information from the request context or authentication token.
@dataclass(frozen=True)
class Principal:
    subject: str = "demo-operator"
    tenant: str = "demo-workspace"
    groups: tuple[str, ...] = ("workspace",)
    admin: bool = True

# here we will define a function principal() that returns a Principal object with default values for demo purposes. In a real application, this function would extract the principal information from the request context or authentication token.
def principal() -> Principal:
    return Principal()