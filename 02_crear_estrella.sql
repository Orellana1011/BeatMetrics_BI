IF DB_ID('BeatMetrics_BI') IS NULL
BEGIN
    CREATE DATABASE BeatMetrics_BI;
END
GO

USE BeatMetrics_BI;
GO

-- 1. DIMENSIONES PRIMERO
CREATE TABLE Dim_Tiempo (
    Id_Tiempo INT PRIMARY KEY,
    Fecha DATE NOT NULL,
    Anio INT NOT NULL,
    Mes TINYINT NOT NULL,
    Nombre_Mes VARCHAR(20) NOT NULL,
    Trimestre TINYINT NOT NULL,
    Dia_Semana VARCHAR(15) NOT NULL,
    Es_Fin_Semana BIT NOT NULL
);
GO

CREATE TABLE Dim_Artista (
    Id_Artista INT PRIMARY KEY,
    Nombre_Artista VARCHAR(120) NOT NULL,
    Pais_Origen VARCHAR(80) NOT NULL,
    Sello_Discografico VARCHAR(100) NOT NULL
);
GO

CREATE TABLE Dim_Cancion (
    Id_Cancion INT PRIMARY KEY,
    Titulo_Cancion VARCHAR(150) NOT NULL,
    Album VARCHAR(150) NOT NULL,
    Genero VARCHAR(60) NOT NULL,
    Anio_Lanzamiento INT NOT NULL,
    Duracion_Segundos INT NOT NULL
);
GO

CREATE TABLE Dim_Region (
    Id_Region INT PRIMARY KEY,
    Pais VARCHAR(80) NOT NULL,
    Region_Geografica VARCHAR(80) NOT NULL,
    Idioma_Principal VARCHAR(50) NOT NULL
);
GO

CREATE TABLE Dim_Dispositivo (
    Id_Dispositivo INT PRIMARY KEY,
    Tipo_Dispositivo VARCHAR(50) NOT NULL,
    Sistema_Operativo VARCHAR(50) NOT NULL,
    Tipo_Plan VARCHAR(40) NOT NULL
);
GO

-- 2. TABLA DE HECHOS DE ULTIMO
CREATE TABLE Hechos_Reproducciones (
    Id_Reproduccion BIGINT PRIMARY KEY,
    Id_Tiempo INT NOT NULL,
    Id_Cancion INT NOT NULL,
    Id_Artista INT NOT NULL,
    Id_Region INT NOT NULL,
    Id_Dispositivo INT NOT NULL,
    Cantidad_Reproducciones INT NOT NULL,
    Segundos_Escuchados INT NOT NULL,
    Cantidad_Saltos INT NOT NULL,
    Cantidad_Likes INT NOT NULL,
    Ingreso_Estimado_USD DECIMAL(10, 4) NOT NULL,
    CONSTRAINT FK_Hechos_Tiempo FOREIGN KEY (Id_Tiempo) REFERENCES Dim_Tiempo(Id_Tiempo),
    CONSTRAINT FK_Hechos_Cancion FOREIGN KEY (Id_Cancion) REFERENCES Dim_Cancion(Id_Cancion),
    CONSTRAINT FK_Hechos_Artista FOREIGN KEY (Id_Artista) REFERENCES Dim_Artista(Id_Artista),
    CONSTRAINT FK_Hechos_Region FOREIGN KEY (Id_Region) REFERENCES Dim_Region(Id_Region),
    CONSTRAINT FK_Hechos_Dispositivo FOREIGN KEY (Id_Dispositivo) REFERENCES Dim_Dispositivo(Id_Dispositivo)
);
GO