# Conteneur qui sert de poste de controle Ansible
FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-client sshpass git \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir ansible-core ansible-pylibssh paramiko openpyxl ansible-lint

RUN ansible-galaxy collection install arista.eos ansible.netcommon

WORKDIR /projet
