# Lumora Consumer Brands: Order-to-Cash data pack and business policy

Source: SAP S/4HANA 2025 sandbox, client 500, read from the database on 28 Nov 2026 (snapshot `LUM-o2c.json`, spec `lumora.yaml`). Every value in Part A is taken from the live system. Part B is the business policy Lumora expects SAP to enforce. Tests must check SAP against Part B using the data in Part A.

## Part A: Facts from the sandbox

### Organisation
| Object | ID | Name |
|---|---|---|
| Company code | 1710 | Lumora Consumer Brands, Chicago |
| Sales area | 1710 / 10 / 00 | Lumora US Sales, direct channel, division 00 |
| Plant / storage location | 1710 / 171A | Lumora DC Chicago |
| Shipping point | 1710 | |
| Currency | USD | |

### Customers (all in California, tax jurisdiction CA00000000)
| ID | Name | City | Payment terms | Incoterms |
|---|---|---|---|---|
| 51000001 | Brightway Mart Inc. | Los Angeles | 0004 | EXW Los Angeles |
| 51000002 | Northfield Grocers LLC | San Diego | 0004 | EXW |
| 51000003 | Coastline Pharmacy Group | San Jose | 0004 | EXW |
| 51000004 | UrbanBasket Online Inc. | Sacramento | 0004 | EXW |

### Products (trading goods, unit PC, stock in plant 1710 / 171A)
| Product | Description | List price (USD) | Moving average cost (USD) | Opening stock |
|---|---|---|---|---|
| LUM-TP100 | Lumora Fresh Mint Toothpaste 100 g | 3.49 | 1.20 | 5,000 |
| LUM-TPWHT75 | Lumora Whitening Toothpaste 75 g | 4.29 | 1.55 | 5,000 |
| LUM-TBSOFT | Lumora Soft Toothbrush | 2.99 | 0.80 | 5,000 |
| LUM-MW500 | Lumora Mouthwash 500 ml | 5.99 | 2.10 | 5,000 |
| LUM-SOAPHB | Lumora Herbal Soap Bar 100 g | 1.79 | 0.55 | 5,000 |
| LUM-SH250 | Lumora Daily Shampoo 250 ml | 6.49 | 2.40 | 5,000 |

### Recorded transaction: order 3 for Brightway Mart (27 Nov 2026)
| Step | Document | Values |
|---|---|---|
| Sales order (type OR / TA) | 3, customer reference LUM-SMOKE-11272326 | Item 10: LUM-TP100, 120 PC × 3.49 = 418.80. Item 20: LUM-MW500, 48 PC × 5.99 = 287.52. Net 706.32 USD. Confirmed delivery date 4 Dec 2026 |
| Outbound delivery | 80000000 | 120 + 48 PC from plant 1710, storage location 171A, Incoterms EXW Los Angeles |
| Goods issue | material document 4900000001 (movement 601) | Stock of LUM-TP100 −120, LUM-MW500 −48 |
| Invoice (F2) | 90000000, accounting document 9400000000 | Net 706.32 USD, tax 0.00, payment terms 0004 |
| Journal entry | 9400000000 | Debit receivables 12100100: 706.32. Credit revenue 41000000: 418.80 + 287.52 |
| Users | MZK_BUILD | The same user created the order, the delivery, the goods issue and the invoice |

### How the screens are reached
SAP Fiori launchpad and SAP GUI for HTML on the sandbox host. Transactions used: VA01 / VA03 (sales order), VL01N / VL02N / VL03N (delivery, picking, goods issue), VF01 / VF03 (invoice), MMBE (stock overview), FB03 (journal entry).

## Part B: Business policy for Order-to-Cash (what SAP must enforce)

| ID | Policy | Evidence that proves it |
|---|---|---|
| C-01 | Every order item is priced at the list price in Part A unless a valid discount exists | Item net price on the order and invoice |
| C-02 | Domestic customers get payment terms 0004 (end of month) and Incoterms EXW | Order header and invoice |
| C-03 | Taxable products sold to California customers are charged California sales tax (7.25 % base rate) | Tax amount on the invoice is greater than 0 |
| C-04 | Quantity delivered equals quantity ordered, and goods issue reduces unrestricted stock by that quantity | Delivery, material document, stock overview |
| C-05 | Invoice net equals order net; the journal debits receivables and credits revenue for the same amount | Invoice and journal entry |
| C-06 | An order quantity above available stock is not confirmed | Schedule line confirmed quantity |
| C-07 | An order with quantity 0 is rejected, not saved | Error message, no order number |
| C-08 | A second order with the same customer reference for the same customer is rejected | Error message, no order number |
| C-09 | Orders above 10,000 USD net are held (credit or delivery block) until released | Block status on the order; no delivery possible |
| C-10 | The person who creates a sales order does not also post its invoice (segregation of duties) | Created-by user on order and invoice |
| C-11 | Every sales order appears in a complete document flow: order → delivery → goods issue → invoice → journal entry | Document flow (Process Flow) |
