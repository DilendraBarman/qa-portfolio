const byTest = (id) => `[data-test="${id}"]`;

function login(user, password = 'secret_sauce') {
  cy.visit('/');
  cy.get(byTest('username')).type(user);
  cy.get(byTest('password')).type(password);
  cy.get(byTest('login-button')).click();
}

describe('saucedemo', () => {
  it('standard user can log in', () => {
    login('standard_user');
    cy.get('.title').should('have.text', 'Products');
  });

  it('locked-out user sees an error', () => {
    login('locked_out_user');
    cy.get(byTest('error')).should('contain.text', 'locked out');
  });

  it('user can complete checkout', () => {
    login('standard_user');
    cy.contains('.inventory_item', 'Sauce Labs Backpack')
      .contains('button', 'Add to cart').click();
    cy.get('.shopping_cart_link').click();
    cy.get(byTest('checkout')).click();
    cy.get(byTest('firstName')).type('Ada');
    cy.get(byTest('lastName')).type('Lovelace');
    cy.get(byTest('postalCode')).type('SW1A 1AA');
    cy.get(byTest('continue')).click();
    cy.get(byTest('finish')).click();
    cy.get('.complete-header').should('have.text', 'Thank you for your order!');
  });
});
