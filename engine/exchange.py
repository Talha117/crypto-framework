import ccxt

def create_exchange(config):
    exchange_class = getattr(ccxt, config["exchange"]["name"])
    
    exchange_config = {
        "apiKey": config["exchange"]["api_key"],
        "secret": config["exchange"]["secret"],
        "enableRateLimit": True,
        "options": {"defaultType": "future"}
    }
    
    if config["exchange"]["testnet"]:
        # Standard way to override URLs is in the constructor config
        # Use testnet.binancefuture.com which is known to work
        testnet_urls = {
            'fapiPublic': 'https://testnet.binancefuture.com/fapi/v1',
            'fapiPrivate': 'https://testnet.binancefuture.com/fapi/v1',
            'public': 'https://testnet.binancefuture.com/fapi/v1',
            'private': 'https://testnet.binancefuture.com/fapi/v1',
            'fapiPrivateV2': 'https://testnet.binancefuture.com/fapi/v2',
            # Override dapi (Coin-M) to use fapi (USDT-M) testnet to prevent hitting production dapi
            'dapiPublic': 'https://testnet.binancefuture.com/fapi/v1',
            'dapiPrivate': 'https://testnet.binancefuture.com/fapi/v1',
        }
        exchange_config['urls'] = {
            'api': testnet_urls,
            'test': testnet_urls
        }

    exchange = exchange_class(exchange_config)

    if config["exchange"]["testnet"]:
        # Disable fetchCurrencies just in case
        exchange.has['fetchCurrencies'] = False
        
        # Monkey patch methods to prevent SAPI calls
        def dummy_method(params={}):
            return {}
        def dummy_list_method(params={}):
            return []
            
        exchange.fetch_currencies = dummy_method
        exchange.sapiGetMarginAllPairs = dummy_list_method
        exchange.sapiGetCapitalConfigGetall = dummy_list_method
        exchange.sapiGetMarginIsolatedAllPairs = dummy_list_method
        exchange.sapiGetMarginIsolatedPairs = dummy_list_method

    return exchange
