type ContentSection = {
  title: string;
  body: string[];
};

export type PageContent = {
  eyebrow: string;
  title: string;
  intro: string;
  sections: ContentSection[];
};

export const PAGE_CONTENT: Record<string, PageContent> = {
  '/nosotros': {
    eyebrow: 'Nuestra marca',
    title: 'Moda contemporanea pensada para verse bien y durar.',
    intro:
      'NOVA nace para ofrecer ropa y accesorios con estetica limpia, materiales curados y una experiencia de compra clara, rapida y confiable.',
    sections: [
      {
        title: 'Lo que defendemos',
        body: [
          'Diseno versatil que funciona de dia y de noche.',
          'Colecciones curadas, sin saturarte con referencias irrelevantes.',
          'Servicio cercano, cambios simples y comunicacion clara.',
        ],
      },
      {
        title: 'Como seleccionamos',
        body: [
          'Elegimos piezas por silueta, funcionalidad, calidad percibida y salida comercial real.',
          'Cada coleccion busca equilibrio entre tendencia, atemporalidad y facilidad de combinar.',
        ],
      },
    ],
  },
  '/faq': {
    eyebrow: 'Ayuda',
    title: 'Preguntas frecuentes antes y despues de comprar.',
    intro:
      'Aqui encuentras respuestas rapidas sobre pedidos, pagos, envios, cambios y tallas.',
    sections: [
      {
        title: 'Envios',
        body: [
          'Trabajamos envios en todo RD con tiempos estimados entre 24 y 72 horas habiles.',
          'Cuando tu compra supera el minimo promocional, el envio puede ser gratis.',
        ],
      },
      {
        title: 'Cambios y devoluciones',
        body: [
          'Aceptamos cambios dentro de 30 dias, siempre que la pieza conserve su estado original.',
          'Si recibes un articulo con inconvenientes, te ayudamos a gestionarlo sin friccion.',
        ],
      },
      {
        title: 'Tallas',
        body: [
          'Cada producto debe mostrar guia de tallas y recomendaciones de fit.',
          'Si tienes dudas, escribenos por WhatsApp antes de comprar.',
        ],
      },
    ],
  },
  '/contacto': {
    eyebrow: 'Atencion',
    title: 'Hablemos de tu pedido o de la pieza ideal para ti.',
    intro:
      'Atendemos dudas de compra, cambios, tallas y disponibilidad. Respuesta rapida por correo o WhatsApp.',
    sections: [
      {
        title: 'Canales',
        body: [
          'Correo: hola@nova-store.com',
          'WhatsApp: +1 (829) 555-0123',
          'Instagram: @nova.store',
        ],
      },
      {
        title: 'Horario',
        body: [
          'Lunes a viernes de 9:00 AM a 6:00 PM.',
          'Sabados de 10:00 AM a 2:00 PM.',
        ],
      },
    ],
  },
  '/guia-de-tallas': {
    eyebrow: 'Fit guide',
    title: 'Compra con mas seguridad usando referencias claras de talla.',
    intro:
      'Nuestras piezas estan pensadas para verse bien en movimiento. Usa estas referencias como punto de partida y revisa cada producto para detalles especificos.',
    sections: [
      {
        title: 'Parte superior',
        body: [
          'XS: pecho 82-88 cm',
          'S: pecho 89-95 cm',
          'M: pecho 96-102 cm',
          'L: pecho 103-110 cm',
          'XL: pecho 111-118 cm',
        ],
      },
      {
        title: 'Calzado',
        body: [
          '36: 23 cm',
          '37: 23.7 cm',
          '38: 24.3 cm',
          '39: 25 cm',
          '40: 25.7 cm',
          '41: 26.3 cm',
        ],
      },
    ],
  },
  '/envios': {
    eyebrow: 'Logistica',
    title: 'Envios claros, tiempos realistas y seguimiento simple.',
    intro: 'Queremos que sepas exactamente que esperar antes y despues de comprar.',
    sections: [
      {
        title: 'Tiempos estimados',
        body: [
          'Santo Domingo: 24 a 48 horas habiles.',
          'Interior del pais: 48 a 72 horas habiles.',
        ],
      },
      {
        title: 'Costos',
        body: [
          'El costo de envio se muestra antes de pagar.',
          'Las promociones de envio gratis se comunican de forma visible en la tienda.',
        ],
      },
    ],
  },
  '/cambios-y-devoluciones': {
    eyebrow: 'Confianza',
    title: 'Queremos que compres con tranquilidad.',
    intro:
      'Si la talla no te quedo, cambiaste de opinion o tu pieza llego con problemas, te acompanamos con un proceso simple.',
    sections: [
      {
        title: 'Condiciones',
        body: [
          'La pieza debe conservar etiquetas y estar sin uso visible.',
          'El plazo sugerido para cambios es de 30 dias despues de recibirla.',
        ],
      },
      {
        title: 'Como solicitarlo',
        body: [
          'Escribenos por WhatsApp o correo con tu numero de pedido.',
          'Te indicaremos el siguiente paso y la forma mas rapida de resolverlo.',
        ],
      },
    ],
  },
  '/privacidad': {
    eyebrow: 'Legal',
    title: 'Protegemos tu informacion y la usamos con criterio.',
    intro:
      'Solo recopilamos la informacion necesaria para procesar pedidos, contactarte y mejorar la experiencia de compra.',
    sections: [
      {
        title: 'Que recopilamos',
        body: [
          'Datos de contacto, direccion de envio, historial de compra y navegacion basica.',
        ],
      },
      {
        title: 'Como la usamos',
        body: [
          'Procesar pedidos, gestionar soporte y comunicarte promociones cuando lo autorices.',
        ],
      },
    ],
  },
  '/terminos': {
    eyebrow: 'Legal',
    title: 'Terminos y condiciones',
    intro:
      'Estas condiciones regulan el uso de la tienda, la compra de productos y las politicas generales del servicio.',
    sections: [
      {
        title: 'Compras y disponibilidad',
        body: [
          'La disponibilidad puede variar por talla, color y demanda.',
          'Nos reservamos el derecho de cancelar pedidos con errores evidentes de precio o stock.',
        ],
      },
      {
        title: 'Responsabilidades',
        body: [
          'El cliente debe ofrecer datos correctos de contacto y envio.',
          'La tienda debe comunicar cualquier incidencia relevante en el pedido.',
        ],
      },
    ],
  },
};
