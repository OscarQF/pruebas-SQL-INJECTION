
USE gamestore;

-- Creacion de la tabla Usuarios
CREATE TABLE Usuarios (
    UsuarioID INT AUTO_INCREMENT PRIMARY KEY,
    Nombre VARCHAR(100) NOT NULL,
    Username VARCHAR(50) UNIQUE NOT NULL,
    Password VARCHAR(100) NOT NULL,
    Email VARCHAR(100),
    Rol VARCHAR(20) DEFAULT 'usuario'
);

-- Creacion de la tabla Videojuegos
CREATE TABLE Videojuegos (
    VideojuegoID INT AUTO_INCREMENT PRIMARY KEY,
    Titulo VARCHAR(100) NOT NULL,
    Plataforma VARCHAR(50),
    Precio DECIMAL(8,2),
    Descripcion TEXT
);

-- Insercion de usuarios ficticios
INSERT INTO Usuarios
(Nombre, Username, Password, Email, Rol)
VALUES
('Administrador', 'admin', 'admin123',
 'admin@example.test', 'admin'),
('Oscar Quero', 'oscar', 'oscar123',
 'oscar@example.test', 'usuario'),
('Mateo Patrel', 'mateo', 'mateo123',
 'mateo@example.test', 'usuario');

-- Insercion de videojuegos
INSERT INTO Videojuegos
(Titulo, Plataforma, Precio, Descripcion)
VALUES
('Minecraft', 'PC', 19.99,
 'Videojuego de construccion y supervivencia'),
('GTA VI', 'PC', 79.99,
 'Videojuego de mundo abierto'),
('Zelda', 'Nintendo Switch', 59.99,
 'Videojuego de aventura'),
('Super Mario Odyssey', 'Nintendo Switch', 49.99,
 'Videojuego de plataformas'),
('God of War', 'PS5', 39.99,
 'Videojuego de accion y aventura'),
('Elden Ring', 'PC', 59.99,
 'Videojuego de rol y accion');

-- Limitacion de privilegios
REVOKE ALL PRIVILEGES, GRANT OPTION
FROM 'app_user'@'%';

GRANT SELECT ON gamestore.*
TO 'app_user'@'%';
