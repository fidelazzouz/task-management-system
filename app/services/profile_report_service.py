class ProfileReportGenerator:

    def generate_profile_report(self, user):
        if user is None:
            raise ValueError("User cannot be None")

        if not hasattr(user, "username") or not hasattr(user, "email"):
            raise ValueError("Invalid user object")

        if not hasattr(user, "projects"):
            raise ValueError("User must have a projects attribute")

        report = (
            "User Profile Report\n"
            "-------------------\n"
            f"Username: {user.username}\n"
            f"Email: {user.email}\n"
            f"Projects: {len(user.projects)}"
        )

        return report


