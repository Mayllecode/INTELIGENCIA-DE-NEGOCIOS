/* Ejecuta en el Motor SQL que contiene OlistDW, con permiso para crear logins.
   Sustituye el valor por la cuenta real de TU servicio SSAS (Tabular o Cubo).
   Para una instancia con nombre suele ser NT SERVICE\MSOLAP$NombreInstancia.
*/
USE [OlistDW];
SET XACT_ABORT ON;
DECLARE @Cuenta sysname = N'NT SERVICE\MSSQLServerOLAPService';
IF OBJECT_ID(N'dbo.OlistPaqueteInfo', N'U') IS NULL
    THROW 51130, N'Este script requiere el OlistDW de la entrega.', 1;
IF NOT EXISTS (SELECT 1 FROM dbo.OlistPaqueteInfo WHERE marca='OlistReproducible-v1')
    THROW 51131, N'La marca de la base no coincide.', 1;
DECLARE @Nombre nvarchar(258) = QUOTENAME(@Cuenta);
DECLARE @CrearLogin nvarchar(max) = N'CREATE LOGIN ' + @Nombre + N' FROM WINDOWS;';
BEGIN TRY
    BEGIN TRANSACTION;
    IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name=@Cuenta)
        EXEC master.sys.sp_executesql @CrearLogin;
    IF USER_ID(@Cuenta) IS NULL
        EXEC(N'CREATE USER ' + @Nombre + N' FOR LOGIN ' + @Nombre + N';');
    EXEC(N'GRANT SELECT ON dbo.Dim_Tiempo TO ' + @Nombre + N';');
    EXEC(N'GRANT SELECT ON dbo.Dim_Cliente TO ' + @Nombre + N';');
    EXEC(N'GRANT SELECT ON dbo.Dim_Producto TO ' + @Nombre + N';');
    EXEC(N'GRANT SELECT ON dbo.Dim_Vendedor TO ' + @Nombre + N';');
    EXEC(N'GRANT SELECT ON dbo.Fact_Ventas TO ' + @Nombre + N';');
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
