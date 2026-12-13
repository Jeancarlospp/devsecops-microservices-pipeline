const { calcularTotal } = require('../../src/pedido');

test.each([
  [4550, 2, 9100],
  [19, 3, 57],
  [1, 100, 100],
  [9_999_999_999, 100, 999_999_999_900],
])('calcula %i centavos por %i unidades sin errores de redondeo', (precio, cantidad, total) => {
  expect(calcularTotal(precio, cantidad)).toBe(total);
});
