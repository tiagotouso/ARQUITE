# Inventário Oficial de Objetos 3D (Blender)

> **Atualizado em:** 2026-11-28 17:54:58  
> **Diretório da biblioteca:** `blender_objects/` (dentro da skill `arquite-biblioteca-objetos`)  
> **Total de objetos:** **222**

## Regra Anti-Duplicidade (Obrigatória)

Antes de criar qualquer objeto novo, **sempre verifique este inventário em TODOS os ambientes** (ou rode `python scripts/update_inventory.py --check "<termo>"`).
- Se o objeto (ou equivalente direto) **já existir em qualquer ambiente**, **NÃO crie outro** — reutilize o `.blend` existente.
- Cuidado especial com objetos compartilháveis entre ambientes (ex.: `banqueta_alta`, `geladeira_duplex`, `mesa_jantar`, `churrasqueira_alvenaria`, `cadeira_escritorio`, `vaso_planta_chao`, `armario_aereo`, etc.).
- Após criar, mover ou remover qualquer objeto, execute `python scripts/update_inventory.py`.

## Resumo por Ambiente

| Ambiente | Pasta | Quantidade |
|---|---|---:|
| Área Externa | `blender_objects/area_externa/` | 7 |
| Área Gourmet | `blender_objects/area_gourmet/` | 10 |
| Banheiro | `blender_objects/banheiro/` | 6 |
| Cozinha | `blender_objects/cozinha/` | 23 |
| Escritório | `blender_objects/escritorio/` | 8 |
| Garagem | `blender_objects/garagem/` | 7 |
| Lavanderia | `blender_objects/lavanderia/` | 8 |
| Plantas e Jardim | `blender_objects/plantas_jardim/` | 108 |
| Quarto Casal | `blender_objects/quarto_casal/` | 6 |
| Quarto Solteiro | `blender_objects/quarto_solteiro/` | 6 |
| Sala | `blender_objects/sala/` | 33 |

## Catálogo Completo por Ambiente

### Área Externa (`area_externa`) — 7 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Banco Jardim | `banco_jardim` | `blender_objects/area_externa/banco_jardim/banco_jardim.blend` | `blender_objects/area_externa/banco_jardim/build_banco_jardim.py` | 4 |
| Cadeira Varanda Bistro | `cadeira_varanda_bistro` | `blender_objects/area_externa/cadeira_varanda_bistro/cadeira_varanda_bistro.blend` | `blender_objects/area_externa/cadeira_varanda_bistro/build_cadeira_varanda_bistro.py` | 4 |
| Churrasqueira Alvenaria | `churrasqueira_alvenaria` | `blender_objects/area_externa/churrasqueira_alvenaria/churrasqueira_alvenaria.blend` | `blender_objects/area_externa/churrasqueira_alvenaria/build_churrasqueira_alvenaria.py` | 4 |
| Espreguicadeira Piscina | `espreguicadeira_piscina` | `blender_objects/area_externa/espreguicadeira_piscina/espreguicadeira_piscina.blend` | `blender_objects/area_externa/espreguicadeira_piscina/build_espreguicadeira_piscina.py` | 4 |
| Guarda Sol Ombrelone | `guarda_sol_ombrelone` | `blender_objects/area_externa/guarda_sol_ombrelone/guarda_sol_ombrelone.blend` | `blender_objects/area_externa/guarda_sol_ombrelone/build_guarda_sol_ombrelone.py` | 4 |
| Mesa Jardim Externa | `mesa_jardim_externa` | `blender_objects/area_externa/mesa_jardim_externa/mesa_jardim_externa.blend` | `blender_objects/area_externa/mesa_jardim_externa/build_mesa_jardim_externa.py` | 4 |
| Mesa Varanda Bistro | `mesa_varanda_bistro` | `blender_objects/area_externa/mesa_varanda_bistro/mesa_varanda_bistro.blend` | `blender_objects/area_externa/mesa_varanda_bistro/build_mesa_varanda_bistro.py` | 4 |

### Área Gourmet (`area_gourmet`) — 10 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Adega Climatizada | `adega_climatizada` | `blender_objects/area_gourmet/adega_climatizada/adega_climatizada.blend` | `blender_objects/area_gourmet/adega_climatizada/build_adega_climatizada.py` | 4 |
| Balcao Bar Bebidas | `balcao_bar_bebidas` | `blender_objects/area_gourmet/balcao_bar_bebidas/balcao_bar_bebidas.blend` | `blender_objects/area_gourmet/balcao_bar_bebidas/build_balcao_bar_bebidas.py` | 4 |
| Cadeira Madeira Rustica | `cadeira_madeira_rustica` | `blender_objects/area_gourmet/cadeira_madeira_rustica/cadeira_madeira_rustica.blend` | `blender_objects/area_gourmet/cadeira_madeira_rustica/build_cadeira_madeira_rustica.py` | 4 |
| Cervejeira Vidro | `cervejeira_vidro` | `blender_objects/area_gourmet/cervejeira_vidro/cervejeira_vidro.blend` | `blender_objects/area_gourmet/cervejeira_vidro/build_cervejeira_vidro.py` | 4 |
| Chopeira Bancada | `chopeira_bancada` | `blender_objects/area_gourmet/chopeira_bancada/chopeira_bancada.blend` | `blender_objects/area_gourmet/chopeira_bancada/build_chopeira_bancada.py` | 4 |
| Conjunto Mesa Rustica 6 Cadeiras | `conjunto_mesa_rustica_6_cadeiras` | `blender_objects/area_gourmet/conjunto_mesa_rustica_6_cadeiras/conjunto_mesa_rustica_6_cadeiras.blend` | `blender_objects/area_gourmet/conjunto_mesa_rustica_6_cadeiras/build_conjunto_mesa_rustica_6_cadeiras.py` | 4 |
| Cooler Bebidas Rodinhas | `cooler_bebidas_rodinhas` | `blender_objects/area_gourmet/cooler_bebidas_rodinhas/cooler_bebidas_rodinhas.blend` | `blender_objects/area_gourmet/cooler_bebidas_rodinhas/build_cooler_bebidas_rodinhas.py` | 4 |
| Forno Pizza Lenha | `forno_pizza_lenha` | `blender_objects/area_gourmet/forno_pizza_lenha/forno_pizza_lenha.blend` | `blender_objects/area_gourmet/forno_pizza_lenha/build_forno_pizza_lenha.py` | 4 |
| Ilha Balcao Gourmet | `ilha_balcao_gourmet` | `blender_objects/area_gourmet/ilha_balcao_gourmet/ilha_balcao_gourmet.blend` | `blender_objects/area_gourmet/ilha_balcao_gourmet/build_ilha_balcao_gourmet.py` | 4 |
| Mesa Madeira Rustica Grande | `mesa_madeira_rustica_grande` | `blender_objects/area_gourmet/mesa_madeira_rustica_grande/mesa_madeira_rustica_grande.blend` | `blender_objects/area_gourmet/mesa_madeira_rustica_grande/build_mesa_madeira_rustica_grande.py` | 4 |

### Banheiro (`banheiro`) — 6 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Banheira Imersao | `banheira_imersao` | `blender_objects/banheiro/banheira_imersao/banheira_imersao.blend` | `blender_objects/banheiro/banheira_imersao/build_banheira_imersao.py` | 4 |
| Box Chuveiro | `box_chuveiro` | `blender_objects/banheiro/box_chuveiro/box_chuveiro.blend` | `blender_objects/banheiro/box_chuveiro/build_box_chuveiro.py` | 4 |
| Espelheira Banheiro | `espelheira_banheiro` | `blender_objects/banheiro/espelheira_banheiro/espelheira_banheiro.blend` | `blender_objects/banheiro/espelheira_banheiro/build_espelheira_banheiro.py` | 4 |
| Gabinete Banheiro Cuba | `gabinete_banheiro_cuba` | `blender_objects/banheiro/gabinete_banheiro_cuba/gabinete_banheiro_cuba.blend` | `blender_objects/banheiro/gabinete_banheiro_cuba/build_gabinete_banheiro_cuba.py` | 4 |
| Toalheiro Cesto Roupa | `toalheiro_cesto_roupa` | `blender_objects/banheiro/toalheiro_cesto_roupa/toalheiro_cesto_roupa.blend` | `blender_objects/banheiro/toalheiro_cesto_roupa/build_toalheiro_cesto_roupa.py` | 4 |
| Vaso Sanitario | `vaso_sanitario` | `blender_objects/banheiro/vaso_sanitario/vaso_sanitario.blend` | `blender_objects/banheiro/vaso_sanitario/build_vaso_sanitario.py` | 4 |

### Cozinha (`cozinha`) — 23 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Airfryer | `airfryer` | `blender_objects/cozinha/airfryer/airfryer.blend` | `blender_objects/cozinha/airfryer/build_airfryer.py` | 4 |
| Armario Aereo | `armario_aereo` | `blender_objects/cozinha/armario_aereo/armario_aereo.blend` | `blender_objects/cozinha/armario_aereo/build_armario_aereo.py` | 4 |
| Balcao Auxiliar | `balcao_auxiliar` | `blender_objects/cozinha/balcao_auxiliar/balcao_auxiliar.blend` | `blender_objects/cozinha/balcao_auxiliar/build_balcao_auxiliar.py` | 4 |
| Balcao Pia | `balcao_pia` | `blender_objects/cozinha/balcao_pia/balcao_pia.blend` | `blender_objects/cozinha/balcao_pia/build_balcao_pia.py` | 4 |
| Banqueta Alta | `banqueta_alta` | `blender_objects/cozinha/banqueta_alta/banqueta_alta.blend` | `blender_objects/cozinha/banqueta_alta/build_banqueta_alta.py` | 4 |
| Botijao Gas | `botijao_gas` | `blender_objects/cozinha/botijao_gas/botijao_gas.blend` | `blender_objects/cozinha/botijao_gas/build_botijao_gas.py` | 4 |
| Cadeira Jantar | `cadeira_jantar` | `blender_objects/cozinha/cadeira_jantar/cadeira_jantar.blend` | `blender_objects/cozinha/cadeira_jantar/build_cadeira_jantar.py` | 4 |
| Cafeteira Eletrica | `cafeteira_eletrica` | `blender_objects/cozinha/cafeteira_eletrica/cafeteira_eletrica.blend` | `blender_objects/cozinha/cafeteira_eletrica/build_cafeteira_eletrica.py` | 4 |
| Coifa Parede | `coifa_parede` | `blender_objects/cozinha/coifa_parede/coifa_parede.blend` | `blender_objects/cozinha/coifa_parede/build_coifa_parede.py` | 4 |
| Escorredor Loucas | `escorredor_loucas` | `blender_objects/cozinha/escorredor_loucas/escorredor_loucas.blend` | `blender_objects/cozinha/escorredor_loucas/build_escorredor_loucas.py` | 4 |
| Fogao 4 Bocas | `fogao_4_bocas` | `blender_objects/cozinha/fogao_4_bocas/fogao_4_bocas.blend` | `blender_objects/cozinha/fogao_4_bocas/build_fogao_4_bocas.py` | 4 |
| Fogao 5 Bocas | `fogao_5_bocas` | `blender_objects/cozinha/fogao_5_bocas/fogao_5_bocas.blend` | `blender_objects/cozinha/fogao_5_bocas/build_fogao_5_bocas.py` | 4 |
| Fogao Industrial | `fogao_industrial` | `blender_objects/cozinha/fogao_industrial/fogao_industrial.blend` | `blender_objects/cozinha/fogao_industrial/build_fogao_industrial.py` | 4 |
| Freezer Horizontal | `freezer_horizontal` | `blender_objects/cozinha/freezer_horizontal/freezer_horizontal.blend` | `blender_objects/cozinha/freezer_horizontal/build_freezer_horizontal.py` | 4 |
| Freezer Vertical | `freezer_vertical` | `blender_objects/cozinha/freezer_vertical/freezer_vertical.blend` | `blender_objects/cozinha/freezer_vertical/build_freezer_vertical.py` | 4 |
| Geladeira Duplex | `geladeira_duplex` | `blender_objects/cozinha/geladeira_duplex/geladeira_duplex.blend` | `blender_objects/cozinha/geladeira_duplex/build_geladeira_duplex.py` | 4 |
| Lava Loucas | `lava_loucas` | `blender_objects/cozinha/lava_loucas/lava_loucas.blend` | `blender_objects/cozinha/lava_loucas/build_lava_loucas.py` | 4 |
| Liquidificador | `liquidificador` | `blender_objects/cozinha/liquidificador/liquidificador.blend` | `blender_objects/cozinha/liquidificador/build_liquidificador.py` | 4 |
| Lixeira Pedal | `lixeira_pedal` | `blender_objects/cozinha/lixeira_pedal/lixeira_pedal.blend` | `blender_objects/cozinha/lixeira_pedal/build_lixeira_pedal.py` | 4 |
| Mesa Jantar | `mesa_jantar` | `blender_objects/cozinha/mesa_jantar/mesa_jantar.blend` | `blender_objects/cozinha/mesa_jantar/build_mesa_jantar.py` | 4 |
| Mesa Jantar Redonda | `mesa_jantar_redonda` | `blender_objects/cozinha/mesa_jantar_redonda/mesa_jantar_redonda.blend` | `blender_objects/cozinha/mesa_jantar_redonda/build_mesa_jantar_redonda.py` | 4 |
| Microondas | `microondas` | `blender_objects/cozinha/microondas/microondas.blend` | `blender_objects/cozinha/microondas/build_microondas.py` | 4 |
| Paneleiro Torre Quente | `paneleiro_torre_quente` | `blender_objects/cozinha/paneleiro_torre_quente/paneleiro_torre_quente.blend` | `blender_objects/cozinha/paneleiro_torre_quente/build_paneleiro_torre_quente.py` | 4 |

### Escritório (`escritorio`) — 8 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Cadeira Executiva Ergonomica | `cadeira_executiva_ergonomica` | `blender_objects/escritorio/cadeira_executiva_ergonomica/cadeira_executiva_ergonomica.blend` | `blender_objects/escritorio/cadeira_executiva_ergonomica/build_cadeira_executiva_ergonomica.py` | 4 |
| Estante Livros Cheia | `estante_livros_cheia` | `blender_objects/escritorio/estante_livros_cheia/estante_livros_cheia.blend` | `blender_objects/escritorio/estante_livros_cheia/build_estante_livros_cheia.py` | 4 |
| Gaveteiro Volante | `gaveteiro_volante` | `blender_objects/escritorio/gaveteiro_volante/gaveteiro_volante.blend` | `blender_objects/escritorio/gaveteiro_volante/build_gaveteiro_volante.py` | 4 |
| Impressora Multifuncional | `impressora_multifuncional` | `blender_objects/escritorio/impressora_multifuncional/impressora_multifuncional.blend` | `blender_objects/escritorio/impressora_multifuncional/build_impressora_multifuncional.py` | 4 |
| Luminaria Articulada Mesa | `luminaria_articulada_mesa` | `blender_objects/escritorio/luminaria_articulada_mesa/luminaria_articulada_mesa.blend` | `blender_objects/escritorio/luminaria_articulada_mesa/build_luminaria_articulada_mesa.py` | 4 |
| Mesa Escritorio L | `mesa_escritorio_l` | `blender_objects/escritorio/mesa_escritorio_l/mesa_escritorio_l.blend` | `blender_objects/escritorio/mesa_escritorio_l/build_mesa_escritorio_l.py` | 4 |
| Monitor Ultrawide | `monitor_ultrawide` | `blender_objects/escritorio/monitor_ultrawide/monitor_ultrawide.blend` | `blender_objects/escritorio/monitor_ultrawide/build_monitor_ultrawide.py` | 4 |
| Notebook Suporte | `notebook_suporte` | `blender_objects/escritorio/notebook_suporte/notebook_suporte.blend` | `blender_objects/escritorio/notebook_suporte/build_notebook_suporte.py` | 4 |

### Garagem (`garagem`) — 7 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Bicicleta | `bicicleta` | `blender_objects/garagem/bicicleta/bicicleta.blend` | `blender_objects/garagem/bicicleta/build_bicicleta.py` | 4 |
| Bmw | `bmw` | `blender_objects/garagem/bmw/bmw.blend` | `blender_objects/garagem/bmw/build_bmw.py` | 4 |
| Camaro | `camaro` | `blender_objects/garagem/camaro/camaro.blend` | `blender_objects/garagem/camaro/build_camaro.py` | 4 |
| Jeep | `jeep` | `blender_objects/garagem/jeep/jeep.blend` | `blender_objects/garagem/jeep/build_jeep.py` | 4 |
| Moto Grande | `moto_grande` | `blender_objects/garagem/moto_grande/moto_grande.blend` | `blender_objects/garagem/moto_grande/build_moto_grande.py` | 4 |
| Patinete | `patinete` | `blender_objects/garagem/patinete/patinete.blend` | `blender_objects/garagem/patinete/build_patinete.py` | 4 |
| Suv | `suv` | `blender_objects/garagem/suv/suv.blend` | `blender_objects/garagem/suv/build_suv.py` | 4 |

### Lavanderia (`lavanderia`) — 8 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Armario Lavanderia | `armario_lavanderia` | `blender_objects/lavanderia/armario_lavanderia/armario_lavanderia.blend` | `blender_objects/lavanderia/armario_lavanderia/build_armario_lavanderia.py` | 4 |
| Balde Limpeza | `balde_limpeza` | `blender_objects/lavanderia/balde_limpeza/balde_limpeza.blend` | `blender_objects/lavanderia/balde_limpeza/build_balde_limpeza.py` | 4 |
| Cesto Roupa Suja | `cesto_roupa_suja` | `blender_objects/lavanderia/cesto_roupa_suja/cesto_roupa_suja.blend` | `blender_objects/lavanderia/cesto_roupa_suja/build_cesto_roupa_suja.py` | 4 |
| Ferro Passar | `ferro_passar` | `blender_objects/lavanderia/ferro_passar/ferro_passar.blend` | `blender_objects/lavanderia/ferro_passar/build_ferro_passar.py` | 4 |
| Maquina Lavar | `maquina_lavar` | `blender_objects/lavanderia/maquina_lavar/maquina_lavar.blend` | `blender_objects/lavanderia/maquina_lavar/build_maquina_lavar.py` | 4 |
| Tabua Passar | `tabua_passar` | `blender_objects/lavanderia/tabua_passar/tabua_passar.blend` | `blender_objects/lavanderia/tabua_passar/build_tabua_passar.py` | 4 |
| Tanque Lavanderia | `tanque_lavanderia` | `blender_objects/lavanderia/tanque_lavanderia/tanque_lavanderia.blend` | `blender_objects/lavanderia/tanque_lavanderia/build_tanque_lavanderia.py` | 4 |
| Varal Chao | `varal_chao` | `blender_objects/lavanderia/varal_chao/varal_chao.blend` | `blender_objects/lavanderia/varal_chao/build_varal_chao.py` | 4 |

### Plantas e Jardim (`plantas_jardim`) — 108 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Aceroleira | `aceroleira` | `blender_objects/plantas_jardim/aceroleira/aceroleira.blend` | `blender_objects/plantas_jardim/aceroleira/build_aceroleira.py` | 4 |
| Agapanto | `agapanto` | `blender_objects/plantas_jardim/agapanto/agapanto.blend` | `blender_objects/plantas_jardim/agapanto/build_agapanto.py` | 4 |
| Agave | `agave` | `blender_objects/plantas_jardim/agave/agave.blend` | `blender_objects/plantas_jardim/agave/build_agave.py` | 4 |
| Alamanda | `alamanda` | `blender_objects/plantas_jardim/alamanda/alamanda.blend` | `blender_objects/plantas_jardim/alamanda/build_alamanda.py` | 4 |
| Alpinia | `alpinia` | `blender_objects/plantas_jardim/alpinia/alpinia.blend` | `blender_objects/plantas_jardim/alpinia/build_alpinia.py` | 4 |
| Amendoim Rasteiro | `amendoim_rasteiro` | `blender_objects/plantas_jardim/amendoim_rasteiro/amendoim_rasteiro.blend` | `blender_objects/plantas_jardim/amendoim_rasteiro/build_amendoim_rasteiro.py` | 4 |
| Amor Perfeito | `amor_perfeito` | `blender_objects/plantas_jardim/amor_perfeito/amor_perfeito.blend` | `blender_objects/plantas_jardim/amor_perfeito/build_amor_perfeito.py` | 4 |
| Anturio | `anturio` | `blender_objects/plantas_jardim/anturio/anturio.blend` | `blender_objects/plantas_jardim/anturio/build_anturio.py` | 4 |
| Arbusto Buxinho | `arbusto_buxinho` | `blender_objects/plantas_jardim/arbusto_buxinho/arbusto_buxinho.blend` | `blender_objects/plantas_jardim/arbusto_buxinho/build_arbusto_buxinho.py` | 4 |
| Arvore Do Viajante | `arvore_do_viajante` | `blender_objects/plantas_jardim/arvore_do_viajante/arvore_do_viajante.blend` | `blender_objects/plantas_jardim/arvore_do_viajante/build_arvore_do_viajante.py` | 4 |
| Arvore Ipe Ornamental | `arvore_ipe_ornamental` | `blender_objects/plantas_jardim/arvore_ipe_ornamental/arvore_ipe_ornamental.blend` | `blender_objects/plantas_jardim/arvore_ipe_ornamental/build_arvore_ipe_ornamental.py` | 4 |
| Aspargo Pendente | `aspargo_pendente` | `blender_objects/plantas_jardim/aspargo_pendente/aspargo_pendente.blend` | `blender_objects/plantas_jardim/aspargo_pendente/build_aspargo_pendente.py` | 4 |
| Azaleia | `azaleia` | `blender_objects/plantas_jardim/azaleia/azaleia.blend` | `blender_objects/plantas_jardim/azaleia/build_azaleia.py` | 4 |
| Babosa | `babosa` | `blender_objects/plantas_jardim/babosa/babosa.blend` | `blender_objects/plantas_jardim/babosa/build_babosa.py` | 4 |
| Begonia | `begonia` | `blender_objects/plantas_jardim/begonia/begonia.blend` | `blender_objects/plantas_jardim/begonia/build_begonia.py` | 4 |
| Bromelia | `bromelia` | `blender_objects/plantas_jardim/bromelia/bromelia.blend` | `blender_objects/plantas_jardim/bromelia/build_bromelia.py` | 4 |
| Cacto Candelabro | `cacto_candelabro` | `blender_objects/plantas_jardim/cacto_candelabro/cacto_candelabro.blend` | `blender_objects/plantas_jardim/cacto_candelabro/build_cacto_candelabro.py` | 4 |
| Cacto Mandacaru | `cacto_mandacaru` | `blender_objects/plantas_jardim/cacto_mandacaru/cacto_mandacaru.blend` | `blender_objects/plantas_jardim/cacto_mandacaru/build_cacto_mandacaru.py` | 4 |
| Cacto Ornamental | `cacto_ornamental` | `blender_objects/plantas_jardim/cacto_ornamental/cacto_ornamental.blend` | `blender_objects/plantas_jardim/cacto_ornamental/build_cacto_ornamental.py` | 4 |
| Cacto Ourico | `cacto_ourico` | `blender_objects/plantas_jardim/cacto_ourico/cacto_ourico.blend` | `blender_objects/plantas_jardim/cacto_ourico/build_cacto_ourico.py` | 4 |
| Camelia | `camelia` | `blender_objects/plantas_jardim/camelia/camelia.blend` | `blender_objects/plantas_jardim/camelia/build_camelia.py` | 4 |
| Canteiro Flores | `canteiro_flores` | `blender_objects/plantas_jardim/canteiro_flores/canteiro_flores.blend` | `blender_objects/plantas_jardim/canteiro_flores/build_canteiro_flores.py` | 4 |
| Capim Do Texas | `capim_do_texas` | `blender_objects/plantas_jardim/capim_do_texas/capim_do_texas.blend` | `blender_objects/plantas_jardim/capim_do_texas/build_capim_do_texas.py` | 4 |
| Capim Dos Pampas | `capim_dos_pampas` | `blender_objects/plantas_jardim/capim_dos_pampas/capim_dos_pampas.blend` | `blender_objects/plantas_jardim/capim_dos_pampas/build_capim_dos_pampas.py` | 4 |
| Capim Rabo De Gato | `capim_rabo_de_gato` | `blender_objects/plantas_jardim/capim_rabo_de_gato/capim_rabo_de_gato.blend` | `blender_objects/plantas_jardim/capim_rabo_de_gato/build_capim_rabo_de_gato.py` | 4 |
| Cerejeira | `cerejeira` | `blender_objects/plantas_jardim/cerejeira/cerejeira.blend` | `blender_objects/plantas_jardim/cerejeira/build_cerejeira.py` | 4 |
| Cheflera | `cheflera` | `blender_objects/plantas_jardim/cheflera/cheflera.blend` | `blender_objects/plantas_jardim/cheflera/build_cheflera.py` | 4 |
| Clusia | `clusia` | `blender_objects/plantas_jardim/clusia/clusia.blend` | `blender_objects/plantas_jardim/clusia/build_clusia.py` | 4 |
| Colar De Perolas | `colar_de_perolas` | `blender_objects/plantas_jardim/colar_de_perolas/colar_de_perolas.blend` | `blender_objects/plantas_jardim/colar_de_perolas/build_colar_de_perolas.py` | 4 |
| Coroa De Cristo | `coroa_de_cristo` | `blender_objects/plantas_jardim/coroa_de_cristo/coroa_de_cristo.blend` | `blender_objects/plantas_jardim/coroa_de_cristo/build_coroa_de_cristo.py` | 4 |
| Costela De Adao | `costela_de_adao` | `blender_objects/plantas_jardim/costela_de_adao/costela_de_adao.blend` | `blender_objects/plantas_jardim/costela_de_adao/build_costela_de_adao.py` | 4 |
| Cravina | `cravina` | `blender_objects/plantas_jardim/cravina/cravina.blend` | `blender_objects/plantas_jardim/cravina/build_cravina.py` | 4 |
| Dichondra | `dichondra` | `blender_objects/plantas_jardim/dichondra/dichondra.blend` | `blender_objects/plantas_jardim/dichondra/build_dichondra.py` | 4 |
| Dinheiro Em Penca | `dinheiro_em_penca` | `blender_objects/plantas_jardim/dinheiro_em_penca/dinheiro_em_penca.blend` | `blender_objects/plantas_jardim/dinheiro_em_penca/build_dinheiro_em_penca.py` | 4 |
| Dipladenia | `dipladenia` | `blender_objects/plantas_jardim/dipladenia/dipladenia.blend` | `blender_objects/plantas_jardim/dipladenia/build_dipladenia.py` | 4 |
| Dracena | `dracena` | `blender_objects/plantas_jardim/dracena/dracena.blend` | `blender_objects/plantas_jardim/dracena/build_dracena.py` | 4 |
| Echeveria | `echeveria` | `blender_objects/plantas_jardim/echeveria/echeveria.blend` | `blender_objects/plantas_jardim/echeveria/build_echeveria.py` | 4 |
| Escova De Garrafa | `escova_de_garrafa` | `blender_objects/plantas_jardim/escova_de_garrafa/escova_de_garrafa.blend` | `blender_objects/plantas_jardim/escova_de_garrafa/build_escova_de_garrafa.py` | 4 |
| Espada De Sao Jorge | `espada_de_sao_jorge` | `blender_objects/plantas_jardim/espada_de_sao_jorge/espada_de_sao_jorge.blend` | `blender_objects/plantas_jardim/espada_de_sao_jorge/build_espada_de_sao_jorge.py` | 4 |
| Estrelicia | `estrelicia` | `blender_objects/plantas_jardim/estrelicia/estrelicia.blend` | `blender_objects/plantas_jardim/estrelicia/build_estrelicia.py` | 4 |
| Filodendro | `filodendro` | `blender_objects/plantas_jardim/filodendro/filodendro.blend` | `blender_objects/plantas_jardim/filodendro/build_filodendro.py` | 4 |
| Flamboyant | `flamboyant` | `blender_objects/plantas_jardim/flamboyant/flamboyant.blend` | `blender_objects/plantas_jardim/flamboyant/build_flamboyant.py` | 4 |
| Gardenia | `gardenia` | `blender_objects/plantas_jardim/gardenia/gardenia.blend` | `blender_objects/plantas_jardim/gardenia/build_gardenia.py` | 4 |
| Geranio | `geranio` | `blender_objects/plantas_jardim/geranio/geranio.blend` | `blender_objects/plantas_jardim/geranio/build_geranio.py` | 4 |
| Gerbera | `gerbera` | `blender_objects/plantas_jardim/gerbera/gerbera.blend` | `blender_objects/plantas_jardim/gerbera/build_gerbera.py` | 4 |
| Girassol | `girassol` | `blender_objects/plantas_jardim/girassol/girassol.blend` | `blender_objects/plantas_jardim/girassol/build_girassol.py` | 4 |
| Grama Amendoim | `grama_amendoim` | `blender_objects/plantas_jardim/grama_amendoim/grama_amendoim.blend` | `blender_objects/plantas_jardim/grama_amendoim/build_grama_amendoim.py` | 4 |
| Grama Esmeralda | `grama_esmeralda` | `blender_objects/plantas_jardim/grama_esmeralda/grama_esmeralda.blend` | `blender_objects/plantas_jardim/grama_esmeralda/build_grama_esmeralda.py` | 4 |
| Grama Preta | `grama_preta` | `blender_objects/plantas_jardim/grama_preta/grama_preta.blend` | `blender_objects/plantas_jardim/grama_preta/build_grama_preta.py` | 4 |
| Grama Sao Carlos | `grama_sao_carlos` | `blender_objects/plantas_jardim/grama_sao_carlos/grama_sao_carlos.blend` | `blender_objects/plantas_jardim/grama_sao_carlos/build_grama_sao_carlos.py` | 4 |
| Heliconia | `heliconia` | `blender_objects/plantas_jardim/heliconia/heliconia.blend` | `blender_objects/plantas_jardim/heliconia/build_heliconia.py` | 4 |
| Hera | `hera` | `blender_objects/plantas_jardim/hera/hera.blend` | `blender_objects/plantas_jardim/hera/build_hera.py` | 4 |
| Hibisco | `hibisco` | `blender_objects/plantas_jardim/hibisco/hibisco.blend` | `blender_objects/plantas_jardim/hibisco/build_hibisco.py` | 4 |
| Hortensia | `hortensia` | `blender_objects/plantas_jardim/hortensia/hortensia.blend` | `blender_objects/plantas_jardim/hortensia/build_hortensia.py` | 4 |
| Ipe Roxo | `ipe_roxo` | `blender_objects/plantas_jardim/ipe_roxo/ipe_roxo.blend` | `blender_objects/plantas_jardim/ipe_roxo/build_ipe_roxo.py` | 4 |
| Ixora | `ixora` | `blender_objects/plantas_jardim/ixora/ixora.blend` | `blender_objects/plantas_jardim/ixora/build_ixora.py` | 4 |
| Jabuticabeira | `jabuticabeira` | `blender_objects/plantas_jardim/jabuticabeira/jabuticabeira.blend` | `blender_objects/plantas_jardim/jabuticabeira/build_jabuticabeira.py` | 4 |
| Jade Vermelha | `jade_vermelha` | `blender_objects/plantas_jardim/jade_vermelha/jade_vermelha.blend` | `blender_objects/plantas_jardim/jade_vermelha/build_jade_vermelha.py` | 4 |
| Jasmim Estrela | `jasmim_estrela` | `blender_objects/plantas_jardim/jasmim_estrela/jasmim_estrela.blend` | `blender_objects/plantas_jardim/jasmim_estrela/build_jasmim_estrela.py` | 4 |
| Jiboia | `jiboia` | `blender_objects/plantas_jardim/jiboia/jiboia.blend` | `blender_objects/plantas_jardim/jiboia/build_jiboia.py` | 4 |
| Jiboia Pendente | `jiboia_pendente` | `blender_objects/plantas_jardim/jiboia_pendente/jiboia_pendente.blend` | `blender_objects/plantas_jardim/jiboia_pendente/build_jiboia_pendente.py` | 4 |
| Kalanchoe | `kalanchoe` | `blender_objects/plantas_jardim/kalanchoe/kalanchoe.blend` | `blender_objects/plantas_jardim/kalanchoe/build_kalanchoe.py` | 4 |
| Lambari Roxo | `lambari_roxo` | `blender_objects/plantas_jardim/lambari_roxo/lambari_roxo.blend` | `blender_objects/plantas_jardim/lambari_roxo/build_lambari_roxo.py` | 4 |
| Lavanda | `lavanda` | `blender_objects/plantas_jardim/lavanda/lavanda.blend` | `blender_objects/plantas_jardim/lavanda/build_lavanda.py` | 4 |
| Lirio | `lirio` | `blender_objects/plantas_jardim/lirio/lirio.blend` | `blender_objects/plantas_jardim/lirio/build_lirio.py` | 4 |
| Lirio Da Paz | `lirio_da_paz` | `blender_objects/plantas_jardim/lirio_da_paz/lirio_da_paz.blend` | `blender_objects/plantas_jardim/lirio_da_paz/build_lirio_da_paz.py` | 4 |
| Liriope | `liriope` | `blender_objects/plantas_jardim/liriope/liriope.blend` | `blender_objects/plantas_jardim/liriope/build_liriope.py` | 4 |
| Magnolia | `magnolia` | `blender_objects/plantas_jardim/magnolia/magnolia.blend` | `blender_objects/plantas_jardim/magnolia/build_magnolia.py` | 4 |
| Manaca Da Serra | `manaca_da_serra` | `blender_objects/plantas_jardim/manaca_da_serra/manaca_da_serra.blend` | `blender_objects/plantas_jardim/manaca_da_serra/build_manaca_da_serra.py` | 4 |
| Margarida | `margarida` | `blender_objects/plantas_jardim/margarida/margarida.blend` | `blender_objects/plantas_jardim/margarida/build_margarida.py` | 4 |
| Moreia | `moreia` | `blender_objects/plantas_jardim/moreia/moreia.blend` | `blender_objects/plantas_jardim/moreia/build_moreia.py` | 4 |
| Murta | `murta` | `blender_objects/plantas_jardim/murta/murta.blend` | `blender_objects/plantas_jardim/murta/build_murta.py` | 4 |
| Oiti | `oiti` | `blender_objects/plantas_jardim/oiti/oiti.blend` | `blender_objects/plantas_jardim/oiti/build_oiti.py` | 4 |
| Oliveira | `oliveira` | `blender_objects/plantas_jardim/oliveira/oliveira.blend` | `blender_objects/plantas_jardim/oliveira/build_oliveira.py` | 4 |
| Onze Horas | `onze_horas` | `blender_objects/plantas_jardim/onze_horas/onze_horas.blend` | `blender_objects/plantas_jardim/onze_horas/build_onze_horas.py` | 4 |
| Orelha De Elefante | `orelha_de_elefante` | `blender_objects/plantas_jardim/orelha_de_elefante/orelha_de_elefante.blend` | `blender_objects/plantas_jardim/orelha_de_elefante/build_orelha_de_elefante.py` | 4 |
| Orquidea | `orquidea` | `blender_objects/plantas_jardim/orquidea/orquidea.blend` | `blender_objects/plantas_jardim/orquidea/build_orquidea.py` | 4 |
| Palmeira Areca | `palmeira_areca` | `blender_objects/plantas_jardim/palmeira_areca/palmeira_areca.blend` | `blender_objects/plantas_jardim/palmeira_areca/build_palmeira_areca.py` | 4 |
| Palmeira Azul | `palmeira_azul` | `blender_objects/plantas_jardim/palmeira_azul/palmeira_azul.blend` | `blender_objects/plantas_jardim/palmeira_azul/build_palmeira_azul.py` | 4 |
| Palmeira Fenix | `palmeira_fenix` | `blender_objects/plantas_jardim/palmeira_fenix/palmeira_fenix.blend` | `blender_objects/plantas_jardim/palmeira_fenix/build_palmeira_fenix.py` | 4 |
| Palmeira Garrafa | `palmeira_garrafa` | `blender_objects/plantas_jardim/palmeira_garrafa/palmeira_garrafa.blend` | `blender_objects/plantas_jardim/palmeira_garrafa/build_palmeira_garrafa.py` | 4 |
| Palmeira Imperial | `palmeira_imperial` | `blender_objects/plantas_jardim/palmeira_imperial/palmeira_imperial.blend` | `blender_objects/plantas_jardim/palmeira_imperial/build_palmeira_imperial.py` | 4 |
| Palmeira Jardim | `palmeira_jardim` | `blender_objects/plantas_jardim/palmeira_jardim/palmeira_jardim.blend` | `blender_objects/plantas_jardim/palmeira_jardim/build_palmeira_jardim.py` | 4 |
| Palmeira Leque | `palmeira_leque` | `blender_objects/plantas_jardim/palmeira_leque/palmeira_leque.blend` | `blender_objects/plantas_jardim/palmeira_leque/build_palmeira_leque.py` | 4 |
| Palmeira Rafis | `palmeira_rafis` | `blender_objects/plantas_jardim/palmeira_rafis/palmeira_rafis.blend` | `blender_objects/plantas_jardim/palmeira_rafis/build_palmeira_rafis.py` | 4 |
| Pata De Vaca | `pata_de_vaca` | `blender_objects/plantas_jardim/pata_de_vaca/pata_de_vaca.blend` | `blender_objects/plantas_jardim/pata_de_vaca/build_pata_de_vaca.py` | 4 |
| Petunia | `petunia` | `blender_objects/plantas_jardim/petunia/petunia.blend` | `blender_objects/plantas_jardim/petunia/build_petunia.py` | 4 |
| Pingo De Ouro | `pingo_de_ouro` | `blender_objects/plantas_jardim/pingo_de_ouro/pingo_de_ouro.blend` | `blender_objects/plantas_jardim/pingo_de_ouro/build_pingo_de_ouro.py` | 4 |
| Pitangueira | `pitangueira` | `blender_objects/plantas_jardim/pitangueira/pitangueira.blend` | `blender_objects/plantas_jardim/pitangueira/build_pitangueira.py` | 4 |
| Pitosporo | `pitosporo` | `blender_objects/plantas_jardim/pitosporo/pitosporo.blend` | `blender_objects/plantas_jardim/pitosporo/build_pitosporo.py` | 4 |
| Planta Jade | `planta_jade` | `blender_objects/plantas_jardim/planta_jade/planta_jade.blend` | `blender_objects/plantas_jardim/planta_jade/build_planta_jade.py` | 4 |
| Planta Rosa | `planta_rosa` | `blender_objects/plantas_jardim/planta_rosa/planta_rosa.blend` | `blender_objects/plantas_jardim/planta_rosa/build_planta_rosa.py` | 4 |
| Pleomele | `pleomele` | `blender_objects/plantas_jardim/pleomele/pleomele.blend` | `blender_objects/plantas_jardim/pleomele/build_pleomele.py` | 4 |
| Podocarpo | `podocarpo` | `blender_objects/plantas_jardim/podocarpo/podocarpo.blend` | `blender_objects/plantas_jardim/podocarpo/build_podocarpo.py` | 4 |
| Primavera | `primavera` | `blender_objects/plantas_jardim/primavera/primavera.blend` | `blender_objects/plantas_jardim/primavera/build_primavera.py` | 4 |
| Primavera Trepadeira | `primavera_trepadeira` | `blender_objects/plantas_jardim/primavera_trepadeira/primavera_trepadeira.blend` | `blender_objects/plantas_jardim/primavera_trepadeira/build_primavera_trepadeira.py` | 4 |
| Quaresmeira | `quaresmeira` | `blender_objects/plantas_jardim/quaresmeira/quaresmeira.blend` | `blender_objects/plantas_jardim/quaresmeira/build_quaresmeira.py` | 4 |
| Rabo De Burro | `rabo_de_burro` | `blender_objects/plantas_jardim/rabo_de_burro/rabo_de_burro.blend` | `blender_objects/plantas_jardim/rabo_de_burro/build_rabo_de_burro.py` | 4 |
| Renda Portuguesa | `renda_portuguesa` | `blender_objects/plantas_jardim/renda_portuguesa/renda_portuguesa.blend` | `blender_objects/plantas_jardim/renda_portuguesa/build_renda_portuguesa.py` | 4 |
| Reseda | `reseda` | `blender_objects/plantas_jardim/reseda/reseda.blend` | `blender_objects/plantas_jardim/reseda/build_reseda.py` | 4 |
| Rosa De Pedra | `rosa_de_pedra` | `blender_objects/plantas_jardim/rosa_de_pedra/rosa_de_pedra.blend` | `blender_objects/plantas_jardim/rosa_de_pedra/build_rosa_de_pedra.py` | 4 |
| Samambaia | `samambaia` | `blender_objects/plantas_jardim/samambaia/samambaia.blend` | `blender_objects/plantas_jardim/samambaia/build_samambaia.py` | 4 |
| Sedum | `sedum` | `blender_objects/plantas_jardim/sedum/sedum.blend` | `blender_objects/plantas_jardim/sedum/build_sedum.py` | 4 |
| Sete Leguas | `sete_leguas` | `blender_objects/plantas_jardim/sete_leguas/sete_leguas.blend` | `blender_objects/plantas_jardim/sete_leguas/build_sete_leguas.py` | 4 |
| Trapoeraba Roxa | `trapoeraba_roxa` | `blender_objects/plantas_jardim/trapoeraba_roxa/trapoeraba_roxa.blend` | `blender_objects/plantas_jardim/trapoeraba_roxa/build_trapoeraba_roxa.py` | 4 |
| Tumbergia | `tumbergia` | `blender_objects/plantas_jardim/tumbergia/tumbergia.blend` | `blender_objects/plantas_jardim/tumbergia/build_tumbergia.py` | 4 |
| Vinca | `vinca` | `blender_objects/plantas_jardim/vinca/vinca.blend` | `blender_objects/plantas_jardim/vinca/build_vinca.py` | 4 |
| Xanadu | `xanadu` | `blender_objects/plantas_jardim/xanadu/xanadu.blend` | `blender_objects/plantas_jardim/xanadu/build_xanadu.py` | 4 |

### Quarto Casal (`quarto_casal`) — 6 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Cama Casal Queen | `cama_casal_queen` | `blender_objects/quarto_casal/cama_casal_queen/cama_casal_queen.blend` | `blender_objects/quarto_casal/cama_casal_queen/build_cama_casal_queen.py` | 4 |
| Espelho Corpo Inteiro | `espelho_corpo_inteiro` | `blender_objects/quarto_casal/espelho_corpo_inteiro/espelho_corpo_inteiro.blend` | `blender_objects/quarto_casal/espelho_corpo_inteiro/build_espelho_corpo_inteiro.py` | 4 |
| Guarda Roupa Casal | `guarda_roupa_casal` | `blender_objects/quarto_casal/guarda_roupa_casal/guarda_roupa_casal.blend` | `blender_objects/quarto_casal/guarda_roupa_casal/build_guarda_roupa_casal.py` | 4 |
| Mesa Cabeceira Casal | `mesa_cabeceira_casal` | `blender_objects/quarto_casal/mesa_cabeceira_casal/mesa_cabeceira_casal.blend` | `blender_objects/quarto_casal/mesa_cabeceira_casal/build_mesa_cabeceira_casal.py` | 4 |
| Penteadeira Espelho | `penteadeira_espelho` | `blender_objects/quarto_casal/penteadeira_espelho/penteadeira_espelho.blend` | `blender_objects/quarto_casal/penteadeira_espelho/build_penteadeira_espelho.py` | 4 |
| Recamier Bau | `recamier_bau` | `blender_objects/quarto_casal/recamier_bau/recamier_bau.blend` | `blender_objects/quarto_casal/recamier_bau/build_recamier_bau.py` | 4 |

### Quarto Solteiro (`quarto_solteiro`) — 6 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Cadeira Escritorio | `cadeira_escritorio` | `blender_objects/quarto_solteiro/cadeira_escritorio/cadeira_escritorio.blend` | `blender_objects/quarto_solteiro/cadeira_escritorio/build_cadeira_escritorio.py` | 4 |
| Cama Solteiro | `cama_solteiro` | `blender_objects/quarto_solteiro/cama_solteiro/cama_solteiro.blend` | `blender_objects/quarto_solteiro/cama_solteiro/build_cama_solteiro.py` | 4 |
| Comoda 4 Gavetas | `comoda_4_gavetas` | `blender_objects/quarto_solteiro/comoda_4_gavetas/comoda_4_gavetas.blend` | `blender_objects/quarto_solteiro/comoda_4_gavetas/build_comoda_4_gavetas.py` | 4 |
| Criado Mudo Solteiro | `criado_mudo_solteiro` | `blender_objects/quarto_solteiro/criado_mudo_solteiro/criado_mudo_solteiro.blend` | `blender_objects/quarto_solteiro/criado_mudo_solteiro/build_criado_mudo_solteiro.py` | 4 |
| Escrivaninha Estudos | `escrivaninha_estudos` | `blender_objects/quarto_solteiro/escrivaninha_estudos/escrivaninha_estudos.blend` | `blender_objects/quarto_solteiro/escrivaninha_estudos/build_escrivaninha_estudos.py` | 4 |
| Guarda Roupa Solteiro | `guarda_roupa_solteiro` | `blender_objects/quarto_solteiro/guarda_roupa_solteiro/guarda_roupa_solteiro.blend` | `blender_objects/quarto_solteiro/guarda_roupa_solteiro/build_guarda_roupa.py` | 4 |

### Sala (`sala`) — 33 itens

| Objeto | Slug | Arquivo `.blend` | Script `.py` | Vistas |
|---|---|---|---|---:|
| Abajur Mesa | `abajur_mesa` | `blender_objects/sala/abajur_mesa/abajur_mesa.blend` | `blender_objects/sala/abajur_mesa/build_abajur_mesa.py` | 4 |
| Aparador Buffet | `aparador_buffet` | `blender_objects/sala/aparador_buffet/aparador_buffet.blend` | `blender_objects/sala/aparador_buffet/build_aparador_buffet.py` | 4 |
| Estante Livreiro | `estante_livreiro` | `blender_objects/sala/estante_livreiro/estante_livreiro.blend` | `blender_objects/sala/estante_livreiro/build_estante_livreiro.py` | 4 |
| Luminaria Piso | `luminaria_piso` | `blender_objects/sala/luminaria_piso/luminaria_piso.blend` | `blender_objects/sala/luminaria_piso/build_luminaria_piso.py` | 4 |
| Mesa Centro | `mesa_centro` | `blender_objects/sala/mesa_centro/mesa_centro.blend` | `blender_objects/sala/mesa_centro/build_mesa_centro.py` | 4 |
| Mesa Centro Vidro Quadrada | `mesa_centro_vidro_quadrada` | `blender_objects/sala/mesa_centro_vidro_quadrada/mesa_centro_vidro_quadrada.blend` | `blender_objects/sala/mesa_centro_vidro_quadrada/build_mesa_centro_vidro_quadrada.py` | 4 |
| Mesa Centro Vidro Redonda | `mesa_centro_vidro_redonda` | `blender_objects/sala/mesa_centro_vidro_redonda/mesa_centro_vidro_redonda.blend` | `blender_objects/sala/mesa_centro_vidro_redonda/build_mesa_centro_vidro_redonda.py` | 4 |
| Mesa Lateral | `mesa_lateral` | `blender_objects/sala/mesa_lateral/mesa_lateral.blend` | `blender_objects/sala/mesa_lateral/build_mesa_lateral.py` | 4 |
| Mesa Lateral Vidro Quadrada | `mesa_lateral_vidro_quadrada` | `blender_objects/sala/mesa_lateral_vidro_quadrada/mesa_lateral_vidro_quadrada.blend` | `blender_objects/sala/mesa_lateral_vidro_quadrada/build_mesa_lateral_vidro_quadrada.py` | 4 |
| Mesa Lateral Vidro Redonda | `mesa_lateral_vidro_redonda` | `blender_objects/sala/mesa_lateral_vidro_redonda/mesa_lateral_vidro_redonda.blend` | `blender_objects/sala/mesa_lateral_vidro_redonda/build_mesa_lateral_vidro_redonda.py` | 4 |
| Painel Ripado Tv | `painel_ripado_tv` | `blender_objects/sala/painel_ripado_tv/painel_ripado_tv.blend` | `blender_objects/sala/painel_ripado_tv/build_painel_ripado_tv.py` | 4 |
| Painel Tv | `painel_tv` | `blender_objects/sala/painel_tv/painel_tv.blend` | `blender_objects/sala/painel_tv/build_painel_tv.py` | 4 |
| Poltrona Decorativa | `poltrona_decorativa` | `blender_objects/sala/poltrona_decorativa/poltrona_decorativa.blend` | `blender_objects/sala/poltrona_decorativa/build_poltrona_decorativa.py` | 4 |
| Puff Redondo | `puff_redondo` | `blender_objects/sala/puff_redondo/puff_redondo.blend` | `blender_objects/sala/puff_redondo/build_puff_redondo.py` | 4 |
| Quadro Abstrato Dourado | `quadro_abstrato_dourado` | `blender_objects/sala/quadro_abstrato_dourado/quadro_abstrato_dourado.blend` | `blender_objects/sala/quadro_abstrato_dourado/build_quadro_abstrato_dourado.py` | 4 |
| Quadro Bauhaus Geometrico | `quadro_bauhaus_geometrico` | `blender_objects/sala/quadro_bauhaus_geometrico/quadro_bauhaus_geometrico.blend` | `blender_objects/sala/quadro_bauhaus_geometrico/build_quadro_bauhaus_geometrico.py` | 4 |
| Quadro Botanico Folhas | `quadro_botanico_folhas` | `blender_objects/sala/quadro_botanico_folhas/quadro_botanico_folhas.blend` | `blender_objects/sala/quadro_botanico_folhas/build_quadro_botanico_folhas.py` | 4 |
| Quadro Decorativo | `quadro_decorativo` | `blender_objects/sala/quadro_decorativo/quadro_decorativo.blend` | `blender_objects/sala/quadro_decorativo/build_quadro_decorativo.py` | 4 |
| Quadro Paisagem Montanhas | `quadro_paisagem_montanhas` | `blender_objects/sala/quadro_paisagem_montanhas/quadro_paisagem_montanhas.blend` | `blender_objects/sala/quadro_paisagem_montanhas/build_quadro_paisagem_montanhas.py` | 4 |
| Quadro Relevo Organico | `quadro_relevo_organico` | `blender_objects/sala/quadro_relevo_organico/quadro_relevo_organico.blend` | `blender_objects/sala/quadro_relevo_organico/build_quadro_relevo_organico.py` | 4 |
| Rack Tv | `rack_tv` | `blender_objects/sala/rack_tv/rack_tv.blend` | `blender_objects/sala/rack_tv/build_rack_tv.py` | 4 |
| Smart Tv 55 | `smart_tv_55` | `blender_objects/sala/smart_tv_55/smart_tv_55.blend` | `blender_objects/sala/smart_tv_55/build_smart_tv_55.py` | 4 |
| Sofa 2 Lugares | `sofa_2_lugares` | `blender_objects/sala/sofa_2_lugares/sofa_2_lugares.blend` | `blender_objects/sala/sofa_2_lugares/build_sofa_2_lugares.py` | 4 |
| Sofa 3 Lugares | `sofa_3_lugares` | `blender_objects/sala/sofa_3_lugares/sofa_3_lugares.blend` | `blender_objects/sala/sofa_3_lugares/build_sofa_3_lugares.py` | 4 |
| Soundbar Subwoofer | `soundbar_subwoofer` | `blender_objects/sala/soundbar_subwoofer/soundbar_subwoofer.blend` | `blender_objects/sala/soundbar_subwoofer/build_soundbar_subwoofer.py` | 4 |
| Tapete Quadrado Felpudo Azul | `tapete_quadrado_felpudo_azul` | `blender_objects/sala/tapete_quadrado_felpudo_azul/tapete_quadrado_felpudo_azul.blend` | `blender_objects/sala/tapete_quadrado_felpudo_azul/build_tapete_quadrado_felpudo_azul.py` | 4 |
| Tapete Quadrado Geometrico | `tapete_quadrado_geometrico` | `blender_objects/sala/tapete_quadrado_geometrico/tapete_quadrado_geometrico.blend` | `blender_objects/sala/tapete_quadrado_geometrico/build_tapete_quadrado_geometrico.py` | 4 |
| Tapete Quadrado Terracota | `tapete_quadrado_terracota` | `blender_objects/sala/tapete_quadrado_terracota/tapete_quadrado_terracota.blend` | `blender_objects/sala/tapete_quadrado_terracota/build_tapete_quadrado_terracota.py` | 4 |
| Tapete Redondo Juta | `tapete_redondo_juta` | `blender_objects/sala/tapete_redondo_juta/tapete_redondo_juta.blend` | `blender_objects/sala/tapete_redondo_juta/build_tapete_redondo_juta.py` | 4 |
| Tapete Redondo Mandala | `tapete_redondo_mandala` | `blender_objects/sala/tapete_redondo_mandala/tapete_redondo_mandala.blend` | `blender_objects/sala/tapete_redondo_mandala/build_tapete_redondo_mandala.py` | 4 |
| Tapete Sala | `tapete_sala` | `blender_objects/sala/tapete_sala/tapete_sala.blend` | `blender_objects/sala/tapete_sala/build_tapete_sala.py` | 4 |
| Tv Para Painel | `tv_para_painel` | `blender_objects/sala/tv_para_painel/tv_para_painel.blend` | `blender_objects/sala/tv_para_painel/build_tv_para_painel.py` | 4 |
| Vaso Planta Chao | `vaso_planta_chao` | `blender_objects/sala/vaso_planta_chao/vaso_planta_chao.blend` | `blender_objects/sala/vaso_planta_chao/build_vaso_planta_chao.py` | 4 |
