CREATE TABLE dbo.[olist_customers_dataset] (
    [customer_id] nvarchar(50) NOT NULL,
    [customer_unique_id] nvarchar(50) NOT NULL,
    [customer_zip_code_prefix] int NOT NULL,
    [customer_city] nvarchar(50) NOT NULL,
    [customer_state] nvarchar(50) NOT NULL,
    PRIMARY KEY ([customer_id])
);

CREATE TABLE dbo.[olist_geolocation_dataset] (
    [geolocation_zip_code_prefix] nvarchar(50) NOT NULL,
    [geolocation_lat] decimal(18,10) NOT NULL,
    [geolocation_lng] decimal(18,10) NOT NULL,
    [geolocation_city] nvarchar(50) NOT NULL,
    [geolocation_state] nvarchar(50) NOT NULL
);

CREATE TABLE dbo.[olist_order_items_dataset] (
    [order_id] nvarchar(50) NOT NULL,
    [order_item_id] int NOT NULL,
    [product_id] nvarchar(50) NOT NULL,
    [seller_id] nvarchar(50) NOT NULL,
    [shipping_limit_date] datetime2(7) NOT NULL,
    [price] float(53) NOT NULL,
    [freight_value] float(53) NOT NULL,
    PRIMARY KEY ([order_id], [order_item_id])
);

CREATE TABLE dbo.[olist_order_payments_dataset] (
    [order_id] nvarchar(50) NOT NULL,
    [payment_sequential] int NOT NULL,
    [payment_type] nvarchar(50) NOT NULL,
    [payment_installments] tinyint NOT NULL,
    [payment_value] float(53) NOT NULL,
    PRIMARY KEY ([order_id], [payment_sequential])
);

CREATE TABLE dbo.[olist_order_reviews_dataset] (
    [review_id] nvarchar(50) NOT NULL,
    [order_id] nvarchar(50) NOT NULL,
    [review_score] tinyint NOT NULL,
    [review_comment_title] nvarchar(50) NULL,
    [review_comment_message] nvarchar(250) NULL,
    [review_creation_date] datetime2(7) NOT NULL,
    [review_answer_timestamp] datetime2(7) NOT NULL
);

CREATE TABLE dbo.[olist_orders_dataset] (
    [order_id] nvarchar(50) NOT NULL,
    [customer_id] nvarchar(50) NULL,
    [order_status] nvarchar(50) NULL,
    [order_purchase_timestamp] datetime2(7) NULL,
    [order_approved_at] datetime2(7) NULL,
    [order_delivered_carrier_date] datetime2(7) NULL,
    [order_delivered_customer_date] datetime2(7) NULL,
    [order_estimated_delivery_date] datetime2(7) NULL,
    PRIMARY KEY ([order_id])
);

CREATE TABLE dbo.[olist_products_dataset] (
    [product_id] nvarchar(50) NOT NULL,
    [product_category_name] nvarchar(50) NULL,
    [product_name_lenght] tinyint NULL,
    [product_description_lenght] smallint NULL,
    [product_photos_qty] tinyint NULL,
    [product_weight_g] int NULL,
    [product_length_cm] int NULL,
    [product_height_cm] int NULL,
    [product_width_cm] int NULL,
    PRIMARY KEY ([product_id])
);

CREATE TABLE dbo.[olist_sellers_dataset] (
    [seller_id] nvarchar(50) NOT NULL,
    [seller_zip_code_prefix] int NOT NULL,
    [seller_city] nvarchar(50) NOT NULL,
    [seller_state] nvarchar(50) NOT NULL,
    PRIMARY KEY ([seller_id])
);

CREATE TABLE dbo.[product_category_name_translation] (
    [product_category_name] nvarchar(50) NOT NULL,
    [product_category_name_english] nvarchar(50) NOT NULL,
    PRIMARY KEY ([product_category_name])
);
ALTER TABLE dbo.[olist_order_items_dataset] ADD FOREIGN KEY ([order_id]) REFERENCES dbo.[olist_orders_dataset] ([order_id]);
ALTER TABLE dbo.[olist_order_items_dataset] ADD FOREIGN KEY ([product_id]) REFERENCES dbo.[olist_products_dataset] ([product_id]);
ALTER TABLE dbo.[olist_order_items_dataset] ADD FOREIGN KEY ([seller_id]) REFERENCES dbo.[olist_sellers_dataset] ([seller_id]);
ALTER TABLE dbo.[olist_order_payments_dataset] ADD FOREIGN KEY ([order_id]) REFERENCES dbo.[olist_orders_dataset] ([order_id]);
ALTER TABLE dbo.[olist_order_reviews_dataset] ADD FOREIGN KEY ([order_id]) REFERENCES dbo.[olist_orders_dataset] ([order_id]);
ALTER TABLE dbo.[olist_orders_dataset] ADD FOREIGN KEY ([customer_id]) REFERENCES dbo.[olist_customers_dataset] ([customer_id]);
