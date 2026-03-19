import React from 'react';
import BuyButton from './BuyButton';

const ProductCard = ({ product }) => {
  return (
    <div className="product-card">
      <h3>{product.name}</h3>
      <p className="description">{product.description}</p>
      <p className="count">{product.count} contacts included</p>
      <p className="price">{product.price_formatted}</p>
      <BuyButton product={product} />
    </div>
  );
};

export default ProductCard;
