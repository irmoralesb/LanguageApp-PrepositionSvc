/* Creates application databases on the SQL Server instance (run as SA via db-init container). */
SET NOCOUNT ON;

IF DB_ID(N'IdentityDB') IS NULL
BEGIN
    CREATE DATABASE IdentityDB;
END;

IF DB_ID(N'PhrasalVerbsDB') IS NULL
BEGIN
    CREATE DATABASE PhrasalVerbsDB;
END;

IF DB_ID(N'PrepositionsDB') IS NULL
BEGIN
    CREATE DATABASE PrepositionsDB;
END;
