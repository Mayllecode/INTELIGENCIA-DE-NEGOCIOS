CREATE TABLE dbo.[Dim_Cliente] (
    [cliente_key] int IDENTITY(1,1) NOT NULL,
    [customer_id] nvarchar(50) NOT NULL,
    [customer_city] nvarchar(100) NULL,
    [customer_state] nvarchar(10) NULL,
    PRIMARY KEY ([cliente_key])
);

CREATE TABLE dbo.[Dim_Producto] (
    [producto_key] int IDENTITY(1,1) NOT NULL,
    [product_id] nvarchar(50) NOT NULL,
    [categoria] nvarchar(100) NULL,
    [categoria_en] nvarchar(100) NULL,
    [peso_g] int NULL,
    [largo_cm] int NULL,
    [alto_cm] int NULL,
    [ancho_cm] int NULL,
    PRIMARY KEY ([producto_key])
);

CREATE TABLE dbo.[Dim_Tiempo] (
    [tiempo_key] int IDENTITY(1,1) NOT NULL,
    [fecha] date NOT NULL,
    [anio] int NULL,
    [mes] int NULL,
    [dia] int NULL,
    [trimestre] int NULL,
    [nombre_mes] nvarchar(20) NULL,
    PRIMARY KEY ([tiempo_key])
);

CREATE TABLE dbo.[Dim_Vendedor] (
    [vendedor_key] int IDENTITY(1,1) NOT NULL,
    [seller_id] nvarchar(50) NOT NULL,
    [seller_city] nvarchar(100) NULL,
    [seller_state] nvarchar(10) NULL,
    PRIMARY KEY ([vendedor_key])
);

CREATE TABLE dbo.[Fact_Ventas] (
    [venta_key] int IDENTITY(1,1) NOT NULL,
    [tiempo_key] int NULL,
    [cliente_key] int NULL,
    [producto_key] int NULL,
    [vendedor_key] int NULL,
    [order_id] nvarchar(50) NULL,
    [order_item_id] int NULL,
    [precio] decimal(10,2) NULL,
    [flete] decimal(10,2) NULL,
    [valor_pago] decimal(10,2) NULL,
    [review_score] int NULL,
    PRIMARY KEY ([venta_key])
);
ALTER TABLE dbo.[Fact_Ventas] ADD FOREIGN KEY ([tiempo_key]) REFERENCES dbo.[Dim_Tiempo] ([tiempo_key]);
ALTER TABLE dbo.[Fact_Ventas] ADD FOREIGN KEY ([cliente_key]) REFERENCES dbo.[Dim_Cliente] ([cliente_key]);
ALTER TABLE dbo.[Fact_Ventas] ADD FOREIGN KEY ([producto_key]) REFERENCES dbo.[Dim_Producto] ([producto_key]);
ALTER TABLE dbo.[Fact_Ventas] ADD FOREIGN KEY ([vendedor_key]) REFERENCES dbo.[Dim_Vendedor] ([vendedor_key]);
