from odoo import models
from odoo.exceptions import UserError

class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        # 1. Ciclo su self: fondamentale perché 'self' può contenere più case
        for record in self:
            if not record.buyer_id:
                raise UserError("Ehi! Non puoi vendere se non mi dici chi compra")
            
            if record.selling_price <= 0:
                raise UserError("Non puoi vendere una casa con prezzo a 0")

            # 2. Creazione della fattura DENTRO il ciclo for
            # Usiamo sudo() per i permessi e creiamo il record
            self.env['account.move'].sudo().create({
                'partner_id': record.buyer_id.id,
                'move_type': 'out_invoice',
                'ref': record.name,
                'invoice_line_ids': [
                    (0, 0, {
                        'name': "Commissione vendita " + record.name,
                        'quantity': 1,
                        'price_unit': record.selling_price * 0.06
                    }),
                    (0, 0, {
                        'name': "Spese amministrative",
                        'quantity': 1,
                        'price_unit': 100.00,
                    })
                    
                        #ESEMPIO
                    #(0, 0, {
                    #    'name': "Sconto benvenuto",
                    #    'quantity': 1,
                    #    'price_unit': -50.00,  #segno MENO così sottrae
                    #})

                    #(0, 0, {
                    #    'name': "Rimborso bollli",
                    #   'quantity': 1,
                    #   'price_unit': -2,
                    #})

                ]             #[(0, 0, {'valori'})] -> Crea (0) un record da Zero (0) con questi Dati ({...})
            })
        return super(EstateProperty, self).action_sold()


"""
              SUPER ESERCIZIO
    
class EstateProperty(models.Model): # Rimosso la 's' finale per coerenza
    _inherit = "estate.property"     # Corretto: ci va il punto '.'

    def action_sold(self):           # Corretto: 'self', non 'seld'

        if not self.buyer_id:
            raise UserError("Non c'è compratore!")

        # Corretto il super: super(Classe, self)
        res = super(EstateProperty, self).action_sold()

        # Corretto: il tipo del registro è 'sale'
        journal = self.env['account.journal'].search([('type', '=', 'sale')], limit = 1)

        tag_immobiliare = self.env['account.account.tag'].search([('type', '=', 'immobiliare')], limit = 1)

        # Corretto: nel create si usano i due punti ':' non l'uguale '='
        invoice_vals = {
            'partner_id': self.buyer_id.id,
            'move_type': 'out_invoice',
            'journal_id': journal.id,      # È sempre bene passargli il journal trovato
            'invoice_line_ids':[(
                0, 0,{
                    'name': "Commissione vendita",
                    'quantity': 1,
                    'price_unit': self.selling_price * 0.06,
                })
                (0, 0, {
                    'name': "Sconto fedeltà",
                    'quantity': 1,
                    'price_unit': if self.selling_price > 500.000: selg.selling_price * 0,95,
                })

            ],

        }

        if tag_immobiliare:  
            invoice_vals['tag_ids'] = [(6, 0, [tag_immobiliare.id])]
            #if tag_immobiliare:
            #"Se la ricerca che abbiamo fatto prima ha prodotto un risultato (ovvero, se il tag esiste davvero nel database)..."

            #invoice_vals['tag_ids'] = ...
            #"...allora aggiungi al mio 'vassoio' dei dati una nuova voce chiamata tag_ids (che è il campo delle etichette sulla fattura)..."

            #[(6, 0, [tag_immobiliare.id])]
            #"...e come valore usa il comando 6, che dice a Odoo: 'Svuota il campo da qualsiasi altro tag predefinito e mettici dentro SOLO l'ID di questo tag Immobiliare'.
        
        self.env['account.move'].create(invoice_vals)

        return res"""






"""<?xml version="1.0" encoding="UTF-8"?>
<odoo>
    <template id="report_property_offers_table"> {/*usiamo templte e non 'record' perchè è un pezzo di codice html che odoo deve disegnare*/}
        <table class="table mt32">{/*classe bootstrap pr una tabella con MarginTop32*/}
            <thead>
                <tr>
                    <th>Prezzo</th>
                    <th>Partner</th>
                    <th>Stato</th>
                </tr>
            </thead>
            <tbody>
                <tr t-foreach="offers" t-as="offer">
                    <td><span t-field="offer.price"/></td>{/* 'span' è l'etichetta invisibile che Odoo usa per sapere esattamente dove e come stampare il dato.*/}
                    <td><span t-field="offer.partner_id"/></td>
                    <td><span t-field="offer.status"/></td>
                {/*guarda le offerte le legge una ad una e di ognuna vede prezzo, 
                partner e stato e le stampa nella tabella*/}
                </tr>
            </tbody>
        </table>
    </template>
villa meh
{/*                                / \
                     SOTTOTEMPLATE  |                         
                --------------------------
                    TEMPLATE PADRE  |
                                   \ /                                              */}

    <template id="report_property_offers">
        <t t-call="web.html_container">{/*prepara il istema a generare un documento html che diventerà pdf*/}
            <t t-foreach="docs" t-as="property">{/* docs: È la lista di tutte le ville che hai selezionato.
                                                    property: È il nome che diamo alla villa che stiamo 
                                                                stampando in questo preciso istante.*/}
                <t t-call="web.external_layout">{/*inserisce intestazione,logo.piè di pagina*/}
                    
                    <div class="page">{/*tutto quello ch c'è deve stare in una pagina*/}
                        <h2><span t-field="property.name"/></h2>
                        <div>
                            <strong>Prezzo richiesto: </strong>
                            <span t-field="property.expected_price"/>
                        </div>

                        <t t-if="property.offer_ids"> {/*se non ci sono offerte passaal 't-esle' sotto*/}
                            <t t-set="offers" t-value="property.offer_ids"/>{/*Crea una variabile chiamata 'offers' 
                                                                                e ci mette dentro le offerte della villa attuale*/}
                            <t t-call="estate.report_property_offers_table"/>{/*Chiama il sotto-template*/}
                        </t>
                        <t t-else="">
                            <p>Non ci sono ancora offerte per questa proprietà.</p>
                        </t>
                    </div>
                </t>
            </t>
        </t>
    </template>

    <template id="report_user_properties">
        <t t-call="web.html_container">
            <t t-foreach="docs" t-as="user">
                <t t-call="web.external_layout">
                    <div class="page">
                        <h1>Venditore: <span t-field="user.name"/></h1>
                        
                        <t t-if="user.property_ids">
                            <t t-foreach="user.property_ids" t-as="property">
                                <div class="mt32">
                                    <h2><span t-field="property.name"/></h2>
                                    
                                    <t t-if="property.offer_ids">
                                        <t t-set="offers" t-value="property.offer_ids"/>
                                        <t t-call="estate.report_property_offers_table"/>
                                    </t>
                                    <t t-else="">
                                        <p>Nessuna offerta per questa proprietà.</p>
                                    </t>
                                </div>
                            </t>
                        </t>
                        <t t-else="">
                            <p>Questo venditore non ha proprietà assegnate.</p>
                        </t>
                        
                    </div>
                </t>
            </t>
        </t>
    </template>

</odoo>"""