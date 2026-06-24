import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional, Any

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
VERSIONS_DIR = os.path.join(DATA_DIR, 'versions')
os.makedirs(VERSIONS_DIR, exist_ok=True)


class VersionManager:
    def _get_resume_versions_dir(self, resume_id: str) -> str:
        path = os.path.join(VERSIONS_DIR, resume_id)
        os.makedirs(path, exist_ok=True)
        return path

    def _get_version_file(self, resume_id: str, version_id: str) -> str:
        return os.path.join(self._get_resume_versions_dir(resume_id), f'{version_id}.json')

    def _get_index_file(self, resume_id: str) -> str:
        return os.path.join(self._get_resume_versions_dir(resume_id), 'index.json')

    def _load_index(self, resume_id: str) -> List[Dict[str, Any]]:
        index_file = self._get_index_file(resume_id)
        if not os.path.exists(index_file):
            return []
        with open(index_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_index(self, resume_id: str, versions: List[Dict[str, Any]]):
        index_file = self._get_index_file(resume_id)
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(versions, f, ensure_ascii=False, indent=2)

    def create_version(
        self, resume_id: str, resume_data: Dict[str, Any],
        version_name: str = '', description: str = ''
    ) -> Dict[str, Any]:
        version_id = str(uuid.uuid4())[:8]
        now = datetime.now().isoformat()

        if not version_name:
            index = self._load_index(resume_id)
            version_name = f'Version {len(index) + 1}'

        version_meta = {
            'version_id': version_id,
            'name': version_name,
            'description': description,
            'created_at': now,
            'updated_at': now,
        }

        version_data = {
            'meta': version_meta,
            'data': resume_data,
        }

        version_file = self._get_version_file(resume_id, version_id)
        with open(version_file, 'w', encoding='utf-8') as f:
            json.dump(version_data, f, ensure_ascii=False, indent=2)

        index = self._load_index(resume_id)
        index.insert(0, version_meta)
        self._save_index(resume_id, index)

        return version_meta

    def list_versions(self, resume_id: str) -> List[Dict[str, Any]]:
        return self._load_index(resume_id)

    def get_version(self, resume_id: str, version_id: str) -> Optional[Dict[str, Any]]:
        version_file = self._get_version_file(resume_id, version_id)
        if not os.path.exists(version_file):
            return None
        with open(version_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def update_version(
        self, resume_id: str, version_id: str,
        name: str = None, description: str = None
    ) -> Optional[Dict[str, Any]]:
        version_data = self.get_version(resume_id, version_id)
        if not version_data:
            return None

        if name is not None:
            version_data['meta']['name'] = name
        if description is not None:
            version_data['meta']['description'] = description
        version_data['meta']['updated_at'] = datetime.now().isoformat()

        version_file = self._get_version_file(resume_id, version_id)
        with open(version_file, 'w', encoding='utf-8') as f:
            json.dump(version_data, f, ensure_ascii=False, indent=2)

        index = self._load_index(resume_id)
        for i, v in enumerate(index):
            if v['version_id'] == version_id:
                index[i] = version_data['meta']
                break
        self._save_index(resume_id, index)

        return version_data['meta']

    def delete_version(self, resume_id: str, version_id: str) -> bool:
        version_file = self._get_version_file(resume_id, version_id)
        if not os.path.exists(version_file):
            return False

        os.remove(version_file)

        index = self._load_index(resume_id)
        index = [v for v in index if v['version_id'] != version_id]
        self._save_index(resume_id, index)

        return True

    def restore_version(self, resume_id: str, version_id: str) -> Optional[Dict[str, Any]]:
        version_data = self.get_version(resume_id, version_id)
        if not version_data:
            return None

        restored_data = version_data['data']
        restored_data['updated_at'] = datetime.now().isoformat()
        return restored_data

    def diff_versions(
        self, resume_id: str, version_id_a: str, version_id_b: str
    ) -> Dict[str, Any]:
        va = self.get_version(resume_id, version_id_a)
        vb = self.get_version(resume_id, version_id_b)

        if not va or not vb:
            return {'error': 'version not found'}

        data_a = va['data']
        data_b = vb['data']

        diff = {
            'added': [],
            'removed': [],
            'changed': [],
        }

        all_keys = set(data_a.keys()) | set(data_b.keys())

        for key in all_keys:
            if key not in data_a:
                diff['added'].append(key)
            elif key not in data_b:
                diff['removed'].append(key)
            elif data_a[key] != data_b[key]:
                if isinstance(data_a[key], list) and isinstance(data_b[key], list):
                    diff['changed'].append({
                        'key': key,
                        'old_count': len(data_a[key]),
                        'new_count': len(data_b[key]),
                    })
                else:
                    diff['changed'].append({'key': key})

        return diff


SHARE_DIR = os.path.join(DATA_DIR, 'shares')
os.makedirs(SHARE_DIR, exist_ok=True)


class ShareManager:
    def _get_share_file(self, share_token: str) -> str:
        return os.path.join(SHARE_DIR, f'{share_token}.json')

    def _load_share(self, share_token: str) -> Optional[Dict[str, Any]]:
        share_file = self._get_share_file(share_token)
        if not os.path.exists(share_file):
            return None
        with open(share_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_share(self, share_token: str, share_data: Dict[str, Any]):
        share_file = self._get_share_file(share_token)
        with open(share_file, 'w', encoding='utf-8') as f:
            json.dump(share_data, f, ensure_ascii=False, indent=2)

    def create_share(
        self, resume_id: str, resume_data: Dict[str, Any],
        template: str = 'classic', title: str = '', expire_days: int = 30
    ) -> Dict[str, Any]:
        share_token = str(uuid.uuid4())[:12]
        now = datetime.now()

        from datetime import timedelta
        expires_at = (now + timedelta(days=expire_days)).isoformat() if expire_days > 0 else None

        share_meta = {
            'share_token': share_token,
            'resume_id': resume_id,
            'title': title or resume_data.get('title', 'My Resume'),
            'name': resume_data.get('name', ''),
            'template': template,
            'created_at': now.isoformat(),
            'expires_at': expires_at,
            'view_count': 0,
            'enabled': True,
        }

        share_data = {
            'meta': share_meta,
            'data': resume_data,
        }

        self._save_share(share_token, share_data)

        return share_meta

    def get_share(self, share_token: str) -> Optional[Dict[str, Any]]:
        share = self._load_share(share_token)
        if not share:
            return None

        meta = share['meta']
        if not meta.get('enabled', True):
            return None

        if meta.get('expires_at'):
            expire_time = datetime.fromisoformat(meta['expires_at'])
            if datetime.now() > expire_time:
                return None

        meta['view_count'] += 1
        share['meta'] = meta
        self._save_share(share_token, share)

        return share

    def list_shares(self, resume_id: str) -> List[Dict[str, Any]]:
        shares = []
        if not os.path.exists(SHARE_DIR):
            return shares
        for filename in os.listdir(SHARE_DIR):
            if not filename.endswith('.json'):
                continue
            token = filename.replace('.json', '')
            share = self._load_share(token)
            if share and share['meta'].get('resume_id') == resume_id:
                shares.append(share['meta'])
        shares.sort(key=lambda x: x['created_at'], reverse=True)
        return shares

    def update_share(
        self, share_token: str, enabled: bool = None,
        expire_days: int = None, title: str = None
    ) -> Optional[Dict[str, Any]]:
        share = self._load_share(share_token)
        if not share:
            return None

        meta = share['meta']

        if enabled is not None:
            meta['enabled'] = enabled
        if title is not None:
            meta['title'] = title
        if expire_days is not None:
            from datetime import timedelta
            meta['expires_at'] = (datetime.now() + timedelta(days=expire_days)).isoformat() if expire_days > 0 else None

        share['meta'] = meta
        self._save_share(share_token, share)
        return meta

    def delete_share(self, share_token: str) -> bool:
        share_file = self._get_share_file(share_token)
        if not os.path.exists(share_file):
            return False
        os.remove(share_file)
        return True
