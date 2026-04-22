from pathlib import Path

from ament_index_python.packages import PackageNotFoundError, get_package_share_directory


class ResourceNotFound(Exception):
    pass


class RosPack:
    def get_path(self, package_name):
        try:
            return get_package_share_directory(package_name)
        except PackageNotFoundError:
            cwd = Path.cwd()
            for package_xml in cwd.rglob("package.xml"):
                if package_xml.parent.name == package_name:
                    return str(package_xml.parent.resolve())
        raise ResourceNotFound(f"Unable to locate package '{package_name}'")
