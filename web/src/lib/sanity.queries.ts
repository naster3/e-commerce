export const getProductsQuery = `*[_type == "product"] | order(_createdAt desc) {
  _id,
  name,
  "slug": slug.current,
  brand,
  category,
  price,
  "image": images[0].asset->url,
  createdAt,
  _createdAt
}`;

export const getProductBySlugQuery = `*[_type == "product" && slug.current == $slug][0] {
  _id,
  name,
  "slug": slug.current,
  brand,
  category,
  price,
  description,
  sizes,
  colors,
  stock,
  isFeatured,
  createdAt,
  _createdAt,
  images[]{asset->{url}}
}`;
