# Transformation Rules Patterns for RDB2RDF Views 

October 17, 2026 

An RDB2RDF view is a triple _W_ = ( _V, S, M_ ) , where: 

- _V_ is the vocabulary of the target ontology; 

- _S_ is the source relational schema; and 

- _M_ is a set of mappings between _V_ and _S_ , dened by transformation rules (TRs). 

## Class Transformation Rule 

A Class Transformation Rule (CTR) associated with class _C_ has the form: 

_ψ_ : _C_ ( _s_ ) _← R_ ( _r_ ) _,_ URI R_ ( _r, s_ ) _, δ_ ( _r_ ) 

where: 

- _ψ_ is the TR identier; 

- _C_ is a class in the vocabulary _V_ ; 

- _R_ is a relation in the source relational schema _S_ ; 

- URI R_ ( _r, s_ ) is the URI constructor predicate of the RDF resource corresponding to _r_ ; 

- _r_ is a tuple variable ranging over tuples of _R_ ; 

- _s_ is the URI generated derived from tuple _r_ ; 

- _δ_ ( _r_ ) is an optional selection condition predicate over tuples of _R_ . 

The relation _R_ is called the pivot relation of the rule, and tuples of _R_ are called pivot tuples. Distinct pivot tuples must generate distinct RDF resources. Two examples of CTR: 

ctr-company-1: org:Company(s) _← company_ ( _c_ ) _,_ URI company_ ( _c, s_ ) ctr-company-2: foaf:Organization(s) _← company_ ( _c_ ) _,_ URI company_ ( _c, s_ ) _,_ ( _c.type_ = S/A ) 

## Object Type Transformation Rule 

A Object Type Transformation Rule (OTR) has the form: 

_ψ_ : _P_ ( _s, o_ ) _← RD_ ( _d_ ) _, BD_ [ _d, s_ ] _, RG_ ( _g_ ) _, BG_ [ _g, o_ ] _, ϕ_ ( _d, g_ ) 

where: 

   - _ψ_ is the TR identier; 

   - _P_ is an object property in _V_ whose domain _D_ and range _G_ are classes in _V_ ; 

-  _RD_ ( _d_ ) _, BD_ [ _d, s_ ] is the right-hand side of the CTR _ψD_ that matches class _D_ with pivot 

- relation _RD_ ; 

1 

-  _RG_ ( _g_ ) _, BG_ [ _g, o_ ] is the right-hand side of the CTR _ψG_ that matches class _G_ with pivot relation _RG_ ; 

- _BD_ [ _d, s_ ] and _BG_ [ _g, o_ ] are the bodies of the transformation rules formed by the URI constructor predicate and the optional conditional selection predicate related to the pivot relations _RD_ and _RG_ , respectively; 

- _ϕ_ is a relational path from _RD_ to _RG_ ; 

- _ϕ_ ( _d, g_ ) is valid if tuple _d_ is connected to tuple _g_ following path _ϕ_ . 

An OTR example is: 

otr-company-1: ex:hasEmployee ( _s, o_ ) _← company_ ( _c_ ) _,_ URI company_ ( _c, s_ ) _, employee_ ( _e_ ) _,_ URI employee_ ( _e, o_ ) _,_ [ _fk_  company_  employee_ ]( _s, o_ ) 

## Data Type Transformation Rule 

There are two patterns for Data Type Transformation Rule (DTR): Local-DTR and PathDTR. 

Local-DTR The attributes belong to the pivot relation. Its transformation rule has the following pattern: 

_ψ_ : _P_ ( _s, v_ ) _← RD_ ( _d_ ) _, BD_ [ _d, s_ ] _,_ nonNull ( _d.A_ 1) _, . . . ,_ nonNull ( _d.Ak_ ) _,_ RDFLiteral ( _d.A_ 1 _, A_ 1 _, RD, v_ 1) _, . . . ,_ RDFLiteral ( _d.Ak, Ak , RD, vK_ ) _, T_ ([ _v_ 1 _, . . . , vk_ ] _, v_ ) 

where: 

   - _ψ_ is the TR identier; 

   - _P_ is a datatype property in _V_ whose domain _D ∈ V_ ; 

-  _RD_ ( _r_ ) _, BD_ [ _r, s_ ] is the right-hand side for the CTR _ψD_ that matches class _D_ with pivot 

- relation _RD_ ; 

   - _A_ 1 _, . . . , Ak_ are attributes of _RD_ ; 

- _T_ is an optional transformation function that transforms values of attributes _A_ 1 _, . . . , Ak_ 

- to values of property _P_ . 

Path-DTR The attributes come from a relation associated with the pivot relation. Its transformation rule has the following pattern: 

_ψ_ : _P_ ( _s, v_ ) _← RD_ ( _d_ ) _, BD_ [ _d, s_ ] _, RG_ ( _g_ ) _,_ nonNull ( _g.A_ 1) _, . . . ,_ nonNull ( _g.Ak_ ) _, RDFLiteral_ ( _g.A_ 1 _, A_ 1 _, RG, v_ 1) _, . . . , RDFLiteral_ ( _g.Ak, Ak , RG, vk_ ) _, T_ ([ _v_ 1 _, . . . , vk_ ] _, v_ ) _, ϕ_ ( _d, g_ ) 

where: 

   - _ψ_ is the TR identier; 

   - _P_ is a datatype property in _V_ with domain _D ∈ V_ ; 

-  _RD_ ( _d_ ) _, BD_ [ _d, s_ ] is the right-hand side for the CTR _ψD_ that matches class _D_ with pivot 

- relation _RD_ ; 

   - _ϕ_ is a relational path from _RD_ to _RG_ ; 

   - _A_ 1 _, . . . , Ak_ are the attributes of _RG_ ; 

- _T_ is an optional transformation function that transforms values of attributes _A_ 1 _, . . . , Ak_ 

- to values of property _P_ . 

