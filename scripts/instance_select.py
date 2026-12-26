import json
import os

import helper


def get_instance_list(mc_path):
    mc_path = os.path.join(mc_path, 'versions/instances/')
    instances = []
    for item in os.listdir(mc_path):
        if os.path.isdir(os.path.join(mc_path, item)):
            instances.append(item)
    return instances


def get_instance_version(mc_path, instance_name):
    instance_path = os.path.join(mc_path, 'versions/instances/', instance_name)
    if os.path.exists(instance_path):
        try:
            with open(os.path.join(instance_path, 'manifest.json'), 'r') as f:
                data = json.load(f)
            loaders = data['minecraft']['modLoaders']
            loader = next((item for item in loaders if item.get('primary')), loaders[0])
            modloader = loader['id']
            mc_version = data['minecraft']['version']

            modloader = helper.get_expected_modloader_name(modloader, mc_version)

            return mc_version, modloader
        except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError):
            print("Missing or invalid manifest.json for instance:", instance_name)

    return None, None


if __name__ == '__main__':
    print(get_instance_list(helper.MC_PATH))