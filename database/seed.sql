INSERT IGNORE INTO generos (nombre, descripcion) VALUES
('Pop', 'Música popular contemporánea.'),
('Rock', 'Género basado en guitarras y batería.'),
('Hip hop', 'Música urbana y rap.'),
('Electrónica', 'Música producida principalmente con instrumentos electrónicos.'),
('Regional mexicano', 'Conjunto de estilos tradicionales y modernos de México.');

INSERT INTO artistas (nombre, pais, genero_principal) VALUES
('Luna Norte', 'México', 'Pop'),
('Circuito Azul', 'México', 'Electrónica'),
('Ritmo Central', 'Colombia', 'Hip hop'),
('Horizonte Rojo', 'España', 'Rock'),
('Raíz del Sur', 'México', 'Regional mexicano');
