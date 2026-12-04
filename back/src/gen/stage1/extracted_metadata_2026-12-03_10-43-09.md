# R2RML Parsing and Normalization

| triples_map_id | logical_table | transformation_function | selection_condition | subject_template | subject_class | rdf_predicate | object_source | object_source_type | attribute_condition | datatype | term_type | object_template | child_column | parent_column | foreign_key |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `<ManufacturerMapping>` | `manufacturers` | — | — | `http://example.com{id}` | `<http://schema.org/Organization>` | `<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>` | `id` | `INT` | `PRIMARY KEY` | — | `rr:IRI` | — | — | — | — |
| `<ManufacturerMapping>` | `manufacturers` | — | — | `http://example.com{id}` | `<http://schema.org/Organization>` | `<http://schema.org/name>` | `name` | `VARCHAR(100)` | `NOT NULL` | `xsd:string` | `rr:Literal` | — | — | — | — |
| `<ManufacturerMapping>` | `manufacturers` | — | — | `http://example.com{id}` | `<http://schema.org/Organization>` | `<http://schema.org/url>` | `homepage` | `VARCHAR(255)` | — | — | `rr:IRI` | — | — | — | — |
| `<ProductMapping>` | `products` | — | — | `http://example.com{product_id}` | `<http://schema.org/Product>` | `<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>` | `product_id` | `INT` | `PRIMARY KEY` | — | `rr:IRI` | — | — | — | — |
| `<ProductMapping>` | `products` | — | — | `http://example.com{product_id}` | `<http://schema.org/Product>` | `<http://schema.org/name>` | `title` | `VARCHAR(150)` | `NOT NULL` | — | `rr:Literal` | — | — | — | — |
| `<ProductMapping>` | `products` | — | — | `http://example.com{product_id}` | `<http://schema.org/Product>` | `<http://schema.org/sku>` | `sku` | `VARCHAR(50)` | `UNIQUE` | — | `rr:Literal` | — | — | — | — |
| `<ProductMapping>` | `products` | — | — | `http://example.com{product_id}` | `<http://schema.org/Product>` | `<http://schema.org/price>` | `price` | `DECIMAL(10, 2)` | — | `xsd:decimal` | `rr:Literal` | — | — | — | — |
| `<ProductMapping>` | `products` | — | — | `http://example.com{product_id}` | `<http://schema.org/Product>` | `<http://schema.org/brand>` | `brand_id` | `INT` | — | — | `rr:IRI` | `http://example.com{id}` | `brand_id` | `id` | — |