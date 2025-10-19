

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import uuid
import itertools

@dataclass
class StoragePlan:
    plan_name: str
    storage_limit: float
    price: float
    max_file_size: float
    features: List[str]

    def upgrade_suggestion(self, used_storage: float) -> Optional[str]:
        usage_pct = (used_storage / self.storage_limit) * 100
        if usage_pct > 80:
            return f"⚠️ Storage at {usage_pct:.1f}%. Consider upgrading from {self.plan_name}."
        return None

class File:
    def __init__(self, name: str, size: float, file_type: str, owner: "User"):
        self.file_id = str(uuid.uuid4())
        self.name = name
        self.size = size
        self.file_type = file_type
        self.owner = owner
        self.upload_date = datetime.now()
        self.last_modified = self.upload_date
        self.version = 1
        self.versions: List[Dict] = []
        self.content: str = ""

    def __enter__(self):
        print(f"Opening file '{self.name}' for editing (v{self.version})…")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.save_version()
        print(f"Auto-saved and closed '{self.name}'.")
        return False

    def edit(self, new_content: str):
        self.content = new_content
        self.last_modified = datetime.now()

    def save_version(self):
        self.versions.append({
            "version": self.version,
            "timestamp": self.last_modified,
            "content": self.content
        })
        self.version += 1
        self.last_modified = datetime.now()

    def __repr__(self):
        return f"File({self.name}, {self.size} MB, v{self.version})"

@dataclass
class ShareLink:
    file: File
    expiry_date: datetime
    password_protected: bool = False
    password: Optional[str] = None
    max_downloads: int = 5
    link_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    download_count: int = 0

    def is_valid(self, password: Optional[str] = None) -> bool:
        if datetime.now() > self.expiry_date:
            return False
        if self.password_protected and password != self.password:
            return False
        if self.download_count >= self.max_downloads:
            return False
        return True

    def record_download(self):
        self.download_count += 1

class Folder:
    _id_counter = itertools.count(1)

    def __init__(self, name: str, owner: "User"):
        self.folder_id = f"F{next(Folder._id_counter):04d}"
        self.name = name
        self.owner = owner
        self.files_list: List[File] = []
        self.subfolders: List[Folder] = []
        self.shared_with: Dict["User", str] = {}
        self.permissions: str = "owner"

    def add_file(self, file: File):
        if file.size > self.owner.storage_plan.max_file_size:
            raise ValueError("File exceeds plan’s max file size limit.")
        self.files_list.append(file)
        self.owner.used_storage += file.size

    def add_subfolder(self, subfolder: "Folder"):
        self.subfolders.append(subfolder)

    def share_with(self, user: "User", permission: str = "view"):
        if permission not in ("view", "edit", "comment"):
            raise ValueError("Permission must be view/edit/comment.")
        self.shared_with[user] = permission

    def total_size(self) -> float:
        size = sum(f.size for f in self.files_list)
        for sf in self.subfolders:
            size += sf.total_size()
        return round(size, 2)

    def search(self, name: Optional[str] = None,
               file_type: Optional[str] = None,
               min_size: float = 0.0,
               max_size: Optional[float] = None) -> List[File]:
        results: List[File] = []
        for f in self.files_list:
            if name and name.lower() not in f.name.lower():
                continue
            if file_type and f.file_type != file_type:
                continue
            if f.size < min_size:
                continue
            if max_size is not None and f.size > max_size:
                continue
            results.append(f)
        for sf in self.subfolders:
            results.extend(sf.search(name, file_type, min_size, max_size))
        return results

    def detect_duplicates(self) -> List[str]:
        seen = {}
        duplicates = []
        for f in self.files_list:
            key = (f.name, f.size)
            if key in seen:
                duplicates.append(f.name)
            else:
                seen[key] = True
        for sf in self.subfolders:
            duplicates.extend(sf.detect_duplicates())
        return duplicates

    def __repr__(self):
        return f"Folder({self.name}, {len(self.files_list)} files, {len(self.subfolders)} subfolders)"

class User:
    def __init__(self, user_id: str, email: str, storage_plan: StoragePlan):
        self.user_id = user_id
        self.email = email
        self.storage_plan = storage_plan
        self.used_storage = 0.0
        self.total_storage = storage_plan.storage_limit
        self.root_folder = Folder("root", self)
        self.shared_folders: List[Folder] = []
        self.trash: Dict[str, Dict] = {}

    def storage_usage_by_type(self) -> Dict[str, float]:
        type_usage: Dict[str, float] = {}
        for f in self._all_files(self.root_folder):
            type_usage[f.file_type] = type_usage.get(f.file_type, 0) + f.size
        return {t: round(s, 2) for t, s in type_usage.items()}

    def _all_files(self, folder: Folder) -> List[File]:
        files = list(folder.files_list)
        for sf in folder.subfolders:
            files.extend(self._all_files(sf))
        return files

    def quota_check(self):
        return self.storage_plan.upgrade_suggestion(self.used_storage)

    def upload_file(self, folder: Folder, name: str, size: float, file_type: str) -> File:
        if self.used_storage + size > self.total_storage:
            raise ValueError("Not enough storage.")
        file = File(name, size, file_type, self)
        folder.add_file(file)
        return file

    def create_folder(self, parent: Folder, name: str) -> Folder:
        new_folder = Folder(name, self)
        parent.add_subfolder(new_folder)
        return new_folder

    def delete_file(self, folder: Folder, file: File):
        folder.files_list.remove(file)
        self.trash[file.file_id] = {
            "file": file,
            "deleted_at": datetime.now()
        }
        print(f"Moved '{file.name}' to trash.")

    def empty_trash(self):
        now = datetime.now()
        for fid, data in list(self.trash.items()):
            if now - data["deleted_at"] > timedelta(days=30):
                print(f"Permanently deleting '{data['file'].name}'.")
                self.used_storage -= data["file"].size
                del self.trash[fid]

    def share_folder(self, folder: Folder, other: "User", permission: str):
        folder.share_with(other, permission)
        other.shared_folders.append(folder)

    def __repr__(self):
        return f"User({self.email}, Used:{self.used_storage:.1f}/{self.total_storage} MB)"

# ------------------------------
# Demo function
# ------------------------------
def demo():
    basic = StoragePlan("Basic", storage_limit=500, price=5.0, max_file_size=100, features=["sharing", "versioning"])
    pro = StoragePlan("Pro", storage_limit=2000, price=15.0, max_file_size=1000, features=["sharing", "versioning", "priority"])

    alice = User("U001", "alice@example.com", basic)
    bob = User("U002", "bob@example.com", pro)

    docs = alice.create_folder(alice.root_folder, "Documents")
    pics = alice.create_folder(alice.root_folder, "Pictures")

    f1 = alice.upload_file(docs, "resume.pdf", 1.2, "pdf")
    f2 = alice.upload_file(pics, "holiday.jpg", 3.5, "jpg")
    f3 = alice.upload_file(pics, "holiday.jpg", 3.5, "jpg")  # duplicate example

    with f1 as file:
        file.edit("Updated resume content.")

    print("\nStorage usage by type:", alice.storage_usage_by_type())
    print("Quota check:", alice.quota_check())

    print("Duplicate files:", alice.root_folder.detect_duplicates())

    found = alice.root_folder.search(file_type="pdf")
    print("Search (pdf):", found)

    alice.share_folder(docs, bob, permission="view")
    print("\nBob’s shared folders:", bob.shared_folders)

    alice.delete_file(pics, f2)
    print("Trash contains:", [d['file'].name for d in alice.trash.values()])

    # Simulate files older than 30 days in trash to show empty_trash output
    for d in alice.trash.values():
        d["deleted_at"] -= timedelta(days=31)
    alice.empty_trash()

    print("\nFinal user state:", alice)

if __name__ == "__main__":
    demo()




