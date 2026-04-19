FROM postgres:latest

RUN apt-get update && \
    apt-get install -y openssh-server python3 && \
    mkdir -p /run/sshd && \
    echo 'root:ansible' | chpasswd && \
    sed -i 's/#PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    rm -rf /var/lib/apt/lists/*

EXPOSE 22 5432

CMD ["/bin/bash", "-c", "/usr/sbin/sshd && docker-entrypoint.sh postgres"]
