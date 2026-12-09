
#!/bin/bash
set -e

mysql --protocol=socket -uroot -p"${MYSQL_ROOT_PASSWORD}" <<-EOSQL
    GRANT ALL PRIVILEGES ON ai_kalender_test.* TO '${MYSQL_USER}'@'%';
    FLUSH PRIVILEGES;
EOSQL
