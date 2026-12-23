"""
Kibana URL helpers: short dashboard URL computation, and computeMenus.
"""

import logging

from es_params import search_kwargs
import state

logger = logging.getLogger()


def compute_kibana_url(dashboard_dict, appl):
    """The short URL of the app's dashboard (period and refresh in `_g`).

    Short URL only: the console no longer uses the long URL, whose `_a=(query:…)` carried the
    search bar, the query filters and the hidden query. A missing dashboard answers `INVALIDURL`.
    """
    if appl.get('config').get('kibanaId') is None:
        return appl.get('config').get('shorturl')

    kibana_id = appl.get('config')['kibanaId']
    base = "/app/dashboards#/view/" + kibana_id

    time = "from:now-7d,mode:quick,to:now"

    if appl.get('config').get('kibanaTime') is not None:
        time = appl.get('config').get('kibanaTime')

    refresh = "refreshInterval:(pause:!t,value:0)"

    if appl.get('timeRefresh') and appl.get('timeRefreshValue'):
        if 'refreshInterval' in appl.get('timeRefreshValue'):
            refresh = appl.get('timeRefreshValue')
        else:
            refresh = 'refreshInterval:(pause:!f,value:' + str(appl.get('timeRefreshValue')) + ')'

    try:
        dash = dashboard_dict[appl.get('config').get('kibanaId')]
    except Exception:
        logger.error("Unable to compute kibana URL")
        logger.error(appl.get('config'))
        return 'INVALIDURL'

    # Kibana 9 reads the panels from the dashboard saved object: only the period/refresh (`_g`)
    # stay in the URL.
    shorturl = base + "?embed=true&_g=(" + refresh + ",time:(" + time + "))"

    space = ''
    # Kibana 9 stores a saved object's spaces in `namespaces` (an array, `['default']` when
    # unassigned); older saved objects carried a single `namespace` string. Reading only
    # `namespace` left a dashboard in another space without its `s/<space>` prefix: the console
    # asked the default space for a dashboard it does not hold.
    namespace = dash.get('_source').get('namespace')
    if not namespace:
        namespaces = dash.get('_source').get('namespaces') or []
        if namespaces:
            namespace = namespaces[0]
    if namespace and namespace != 'default':
        space = 's/' + namespace

    return ('./kibananyx/' + space + shorturl).replace("//", "/")


def get_dict_dashboards(es):
    query = {
        "query": {
            "bool": {
                "must": [{"query_string": {"query": "type: dashboard"}}]
            }
        }
    }
    res = es.search(index=".kibana*", size=10000, **search_kwargs(query))
    return {dash['_id'].split(':')[-1]: dash for dash in res['hits']['hits']}


def computeMenus(usr, token, apptag):
    from es_helpers import refresh_translations, get_translated_item

    refresh_translations()
    res3 = state.es.search(size=1000, index="nyx_app", sort=[{"order": "asc"}])
    dict_dashboard = get_dict_dashboards(state.es)

    categories = {}
    for app in res3["hits"]["hits"]:
        appl = app["_source"]
        appl["rec_id"] = app["_id"]

        if "privileges" in usr["_source"] and "privileges" in appl and \
                "admin" not in usr["_source"]["privileges"]:
            if len([value for value in usr["_source"]["privileges"]
                    if value in appl["privileges"]]) == 0:
                continue

        if apptag == "console":
            if "apptags" in appl and len(appl["apptags"]) > 0 and apptag not in appl["apptags"]:
                continue
        else:
            if "apptags" not in appl or len(appl["apptags"]) == 0:
                continue
            if apptag not in appl["apptags"]:
                continue

        if appl.get("type") == "kibana":
            logger.info('compute kibana url for : ' + str(appl.get('title')))

            config = appl["config"]
            old_kibana_shorturl = config.get("shorturl")

            try:
                config["shorturl"] = compute_kibana_url(dict_dashboard, appl)
            except Exception:
                logger.error("Unable to compute kibana url", exc_info=True)
                config["shorturl"] = old_kibana_shorturl

            if old_kibana_shorturl != config.get("shorturl"):
                logger.warning(
                    'the short url calculated for app: ' + appl.get('title') +
                    ' is desync from the database (ES)'
                )
                logger.warning(config.get("shorturl"))
                logger.warning(old_kibana_shorturl)
                logger.warning('we have to update database !!!')
                app_to_index = appl.copy()
                del app_to_index['rec_id']
                state.es.index(index=app['_index'], id=app['_id'], document=app_to_index)

        if appl["category"] not in categories:
            categories[appl["category"]] = {"subcategories": {}}

        if "subcategory" in appl and \
                appl["subcategory"] in categories[appl["category"]]["subcategories"]:
            target = categories[appl["category"]]["subcategories"][appl["subcategory"]]
        elif "subcategory" in appl and \
                appl["subcategory"] not in categories[appl["category"]]["subcategories"]:
            target = categories[appl["category"]]["subcategories"][appl["subcategory"]] = []
        else:
            if "" in categories[appl["category"]]["subcategories"]:
                target = categories[appl["category"]]["subcategories"][""]
            else:
                target = categories[appl["category"]]["subcategories"][""] = []
        target.append(appl)

    finalcategory = []

    language = usr["_source"]["language"]
    logger.info("User language:" + language)

    for key in categories:
        loc_cat = get_translated_item(language, "menus", key)
        finalcategory.append({"category": key, "loc_category": loc_cat, "submenus": []})
        target = finalcategory[-1]
        for key2 in categories[key]:
            for key3 in categories[key][key2]:
                loc_sub = get_translated_item(language, "menus", key3)
                target["submenus"].append({"title": key3, "loc_title": loc_sub, "apps": []})
                for appli in categories[key][key2][key3]:
                    del appli["category"]
                    if "subcategory" in appli:
                        del appli["subcategory"]
                    if "order" in appli:
                        del appli["order"]
                    if "privileges" in appli:
                        del appli["privileges"]
                    appli["loc_title"] = get_translated_item(language, "menus", appli["title"])
                    target["submenus"][-1]["apps"].append(appli)

                if len(target["submenus"][-1]["apps"]) > 0 and \
                        "icon" in target["submenus"][-1]["apps"][0]:
                    target["submenus"][-1]["icon"] = target["submenus"][-1]["apps"][0]["icon"]

    return finalcategory
