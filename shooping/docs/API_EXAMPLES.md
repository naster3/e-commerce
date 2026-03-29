# 📮 API Testing Examples - Shopping Cart Service

Colección de ejemplos para testing manual de la API.

## 🔗 Base URL
```
http://localhost:5000/api/v1
```

---

## 1️⃣ Health Check

### Request
```http
GET /health HTTP/1.1
Host: localhost:5000
```

### cURL
```bash
curl http://localhost:5000/api/v1/health
```

### Response
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-01-01T00:00:00Z"
}
```

---

## 2️⃣ Crear Carrito

### Request
```http
POST /carts HTTP/1.1
Host: localhost:5000
Content-Type: application/json

{
  "currency": "DOP"
}
```

### cURL
```bash
curl -X POST http://localhost:5000/api/v1/carts \
  -H "Content-Type: application/json" \
  -d '{"currency": "DOP"}'
```

### Response
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": null,
  "currency": "DOP",
  "items": [],
  "subtotal": {"amount": "0.00", "currency": "DOP"},
  "discount_total": {"amount": "0.00", "currency": "DOP"},
  "tax_total": {"amount": "0.00", "currency": "DOP"},
  "shipping_total": {"amount": "0.00", "currency": "DOP"},
  "grand_total": {"amount": "0.00", "currency": "DOP"},
  "status": "active",
  "items_count": 0,
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

---

## 3️⃣ Agregar Item al Carrito

### Request
```http
POST /carts/{CART_ID}/items HTTP/1.1
Host: localhost:5000
Content-Type: application/json

{
  "sku": "SHIRT-001",
  "name": "Camisa de algodón azul",
  "qty": 2,
  "unit_price": "899.00",
  "metadata": {
    "size": "M",
    "color": "blue"
  }
}
```

### cURL
```bash
CART_ID="550e8400-e29b-41d4-a716-446655440000"

curl -X POST "http://localhost:5000/api/v1/carts/${CART_ID}/items" \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "SHIRT-001",
    "name": "Camisa de algodón azul",
    "qty": 2,
    "unit_price": "899.00",
    "metadata": {"size": "M", "color": "blue"}
  }'
```

### Más ejemplos de items
```bash
# Pantalón
curl -X POST "http://localhost:5000/api/v1/carts/${CART_ID}/items" \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "PANTS-001",
    "name": "Pantalón de mezclilla negro",
    "qty": 1,
    "unit_price": "1499.00",
    "metadata": {"size": "32", "color": "black"}
  }'

# Zapatos
curl -X POST "http://localhost:5000/api/v1/carts/${CART_ID}/items" \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "SHOES-001",
    "name": "Zapatos deportivos blancos",
    "qty": 1,
    "unit_price": "2499.00",
    "metadata": {"size": "42", "color": "white"}
  }'
```

---

## 4️⃣ Obtener Carrito

### Request
```http
GET /carts/{CART_ID} HTTP/1.1
Host: localhost:5000
```

### cURL
```bash
curl http://localhost:5000/api/v1/carts/${CART_ID}
```

---

## 5️⃣ Actualizar Cantidad de Item

### Request
```http
PATCH /carts/{CART_ID}/items/{ITEM_ID} HTTP/1.1
Host: localhost:5000
Content-Type: application/json

{
  "qty": 5
}
```

### cURL
```bash
ITEM_ID="660e8400-e29b-41d4-a716-446655440000"

curl -X PATCH "http://localhost:5000/api/v1/carts/${CART_ID}/items/${ITEM_ID}" \
  -H "Content-Type: application/json" \
  -d '{"qty": 5}'
```

---

## 6️⃣ Eliminar Item del Carrito

### Request
```http
DELETE /carts/{CART_ID}/items/{ITEM_ID} HTTP/1.1
Host: localhost:5000
```

### cURL
```bash
curl -X DELETE "http://localhost:5000/api/v1/carts/${CART_ID}/items/${ITEM_ID}"
```

---

## 7️⃣ Calcular Precios (con ITBIS 18%)

### Request
```http
GET /carts/{CART_ID}/prices HTTP/1.1
Host: localhost:5000
```

### cURL
```bash
curl http://localhost:5000/api/v1/carts/${CART_ID}/prices
```

### Ejemplo de Response
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "subtotal": {"amount": "4897.00", "currency": "DOP"},
  "discount_total": {"amount": "0.00", "currency": "DOP"},
  "tax_total": {"amount": "881.46", "currency": "DOP"},
  "shipping_total": {"amount": "0.00", "currency": "DOP"},
  "grand_total": {"amount": "5778.46", "currency": "DOP"},
  "items": [...]
}
```

**Cálculo:**
- Subtotal: DOP 4,897.00
- ITBIS (18%): DOP 881.46
- **Total: DOP 5,778.46**

---

## 8️⃣ Checkout

### Request
```http
POST /carts/{CART_ID}/checkout HTTP/1.1
Host: localhost:5000
```

### cURL
```bash
curl -X POST "http://localhost:5000/api/v1/carts/${CART_ID}/checkout"
```

### Response
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "checked_out",
  "grand_total": {"amount": "5778.46", "currency": "DOP"},
  ...
}
```

---

## 9️⃣ Fusionar Carritos (al hacer login)

### Request
```http
POST /carts/{TARGET_CART_ID}/merge HTTP/1.1
Host: localhost:5000
Content-Type: application/json

{
  "source_cart_id": "770e8400-e29b-41d4-a716-446655440000"
}
```

### cURL
```bash
TARGET_CART_ID="550e8400-e29b-41d4-a716-446655440000"
SOURCE_CART_ID="770e8400-e29b-41d4-a716-446655440000"

curl -X POST "http://localhost:5000/api/v1/carts/${TARGET_CART_ID}/merge" \
  -H "Content-Type: application/json" \
  -d "{\"source_cart_id\": \"${SOURCE_CART_ID}\"}"
```

---

## 🎯 Flujo Completo de Testing

```bash
#!/bin/bash
# Script completo de testing

API_URL="http://localhost:5000/api/v1"

# 1. Health check
echo "1. Health check..."
curl -s ${API_URL}/health | jq

# 2. Crear carrito
echo -e "\n2. Creando carrito..."
CART_RESPONSE=$(curl -s -X POST ${API_URL}/carts \
  -H "Content-Type: application/json" \
  -d '{"currency": "DOP"}')
CART_ID=$(echo $CART_RESPONSE | jq -r '.id')
echo "Cart ID: ${CART_ID}"

# 3. Agregar items
echo -e "\n3. Agregando items..."
curl -s -X POST "${API_URL}/carts/${CART_ID}/items" \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "SHIRT-001",
    "name": "Camisa azul",
    "qty": 2,
    "unit_price": "899.00"
  }' | jq '.items_count'

curl -s -X POST "${API_URL}/carts/${CART_ID}/items" \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "PANTS-001",
    "name": "Pantalón negro",
    "qty": 1,
    "unit_price": "1499.00"
  }' | jq '.items_count'

# 4. Calcular precios
echo -e "\n4. Calculando precios..."
PRICE_RESPONSE=$(curl -s "${API_URL}/carts/${CART_ID}/prices")
echo $PRICE_RESPONSE | jq '{
  subtotal: .subtotal,
  tax: .tax_total,
  total: .grand_total
}'

# 5. Ver carrito completo
echo -e "\n5. Carrito completo:"
curl -s "${API_URL}/carts/${CART_ID}" | jq

# 6. Checkout
echo -e "\n6. Haciendo checkout..."
curl -s -X POST "${API_URL}/carts/${CART_ID}/checkout" | jq '.status'

echo -e "\n✅ Testing completo!"
```

---

## 📝 Notas

### Códigos de Estado HTTP
- `200` OK - Operación exitosa
- `201` Created - Recurso creado
- `400` Bad Request - Error de validación
- `404` Not Found - Recurso no encontrado
- `500` Internal Server Error - Error del servidor

### Headers Importantes
- `Content-Type: application/json` - Siempre para POST/PATCH
- `X-Correlation-ID` - ID de correlación (automático)

### Reglas de Negocio
- Cantidad mínima por item: 1
- Cantidad máxima por item: 10
- ITBIS (18%) se aplica al subtotal
- Currency por defecto: DOP (Peso Dominicano)

---

## 🔍 Validaciones

### Error: Cantidad Inválida
```json
{
  "code": "INVALID_QUANTITY",
  "message": "Cantidad inválida: 0 - debe ser mayor a 0"
}
```

### Error: Máximo Excedido
```json
{
  "code": "MAX_QUANTITY_EXCEEDED",
  "message": "La cantidad máxima permitida por item es 10"
}
```

### Error: Carrito No Encontrado
```json
{
  "code": "CART_NOT_FOUND",
  "message": "Carrito 550e8400-e29b-41d4-a716-446655440000 no encontrado"
}
```

---

## 🚀 Tips

1. **Guardar el CART_ID** después de crear el carrito
2. **Usar jq** para formatear JSON: `curl ... | jq`
3. **Variables de entorno** para IDs:
   ```bash
   export CART_ID="tu-cart-id"
   export ITEM_ID="tu-item-id"
   ```
4. **Postman Collection**: Importar estos ejemplos en Postman

---

**¡Listo para probar la API!** 🎉
