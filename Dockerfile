FROM php:8.3-fpm

# System-Pakete (schlank) + Build-Deps für PHP-Exts
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
    git unzip zip curl \
    libicu-dev libpq-dev libzip-dev \
 && docker-php-ext-install -j$(nproc) intl zip opcache pdo_pgsql \
 && apt-get purge -y --auto-remove \
 && rm -rf /var/lib/apt/lists/*

# Composer
COPY --from=composer:2 /usr/bin/composer /usr/local/bin/composer

# Symfony CLI
RUN curl -sS https://get.symfony.com/cli/installer | bash \
 && mv /root/.symfony*/bin/symfony /usr/local/bin/symfony

# Arbeitsverzeichnis
WORKDIR /var/www

# Non-root User wie auf dem Host (1000:1000)
RUN useradd -m -u 1000 devuser \
 && chown -R devuser:devuser /var/www \
 && mkdir -p /home/devuser/.composer \
 && chown -R devuser:devuser /home/devuser

USER devuser

# Git-Identität (optional)
RUN git config --global user.name "Tim" \
 && git config --global user.email "webmaster@tim18ter.de"
