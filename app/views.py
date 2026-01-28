from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Avg, Max, Min
from django.contrib.auth.views import LoginView
from django.contrib.auth import logout
from datetime import timedelta
from .models import Asset, Price
import json
from django.contrib.auth.decorators import login_required 


@login_required 
def dashboard(request):
    """Enhanced dashboard with better data organization"""
    assets = Asset.objects.all()
    data_list = []

    for asset in assets:
        prices = Price.objects.filter(asset=asset).order_by('-date')[:30]

        if not prices:
            continue

        latest_price = prices[0]
        previous_price = prices[1] if len(prices) > 1 else None

        # Calculate daily variation
        variation = 0
        abs_variation = 0
        if previous_price and previous_price.value_mru > 0:
            variation = ((latest_price.value_mru - previous_price.value_mru) / previous_price.value_mru) * 100
            abs_variation = abs(variation)

        # Calculate weekly variation (7 days)
        weekly_variation = 0
        week_price = prices[7] if len(prices) > 7 else None
        if week_price and week_price.value_mru > 0:
            weekly_variation = ((latest_price.value_mru - week_price.value_mru) / week_price.value_mru) * 100

        # Calculate monthly variation (30 days)
        monthly_variation = 0
        month_price = prices[29] if len(prices) > 29 else None
        if month_price and month_price.value_mru > 0:
            monthly_variation = ((latest_price.value_mru - month_price.value_mru) / month_price.value_mru) * 100

        data_list.append({
            'asset': asset,
            'latest': latest_price,
            'variation': variation,
            'abs_variation': abs_variation,
            'weekly_variation': weekly_variation,
            'monthly_variation': monthly_variation,
        })

    # Separate by category
    currencies = [d for d in data_list if d['asset'].category == 'currency']
    commodities = [d for d in data_list if d['asset'].category == 'commodity']

    context = {
        'data': data_list,
        'currencies': currencies,
        'commodities': commodities,
        'total_assets': len(data_list),
    }

    return render(request, 'dashboard.html', context)

@login_required 
def asset_detail(request, code):
    """Detailed view for a specific asset with historical data"""
    asset = get_object_or_404(Asset, code=code)

    # Get time range from request (default 2 years)
    days = int(request.GET.get('days', 730))

    # Get historical prices
    prices = Price.objects.filter(asset=asset).order_by('-date')[:days]

    if not prices:
        context = {'asset': asset, 'error': 'No price data available'}
        return render(request, 'asset_detail.html', context)

    latest_price = prices[0]

    # Calculate statistics
    price_values = [float(p.value_mru) for p in prices]
    stats = {
        'current': float(latest_price.value_mru),
        'max': max(price_values),
        'min': min(price_values),
        'avg': sum(price_values) / len(price_values),
        'count': len(prices)
    }

    # Prepare chart data (reverse for chronological order)
    chart_data = {
        'dates': [p.date.strftime('%Y-%m-%d') for p in reversed(prices)],
        'values': [float(p.value_mru) for p in reversed(prices)]
    }

    # Calculate variations
    variations = {}
    periods = {'daily': 1, 'weekly': 7, 'monthly': 30, 'yearly': 365}

    for period_name, days_back in periods.items():
        if len(prices) > days_back:
            old_price = prices[days_back]
            if old_price.value_mru > 0:
                change = ((latest_price.value_mru - old_price.value_mru) / old_price.value_mru) * 100
                variations[period_name] = {
                    'percentage': float(change),
                    'absolute': float(latest_price.value_mru - old_price.value_mru)
                }

    context = {
        'asset': asset,
        'latest_price': latest_price,
        'stats': stats,
        'variations': variations,
        'chart_data': json.dumps(chart_data),
        'days': days,
    }

    return render(request, 'asset_detail.html', context)

@login_required 
def comparison(request):
    """Compare multiple assets side by side"""
    # Get selected assets from query params
    selected_codes = request.GET.getlist('assets')
    days = int(request.GET.get('days', 365))

    assets = Asset.objects.all()
    comparison_data = []
    chart_data = {'dates': [], 'series': []}

    if selected_codes:
        for code in selected_codes:
            try:
                asset = Asset.objects.get(code=code)
                prices = Price.objects.filter(asset=asset).order_by('-date')[:days]

                if prices:
                    latest = prices[0]
                    oldest = prices[len(prices)-1]

                    # Calculate overall change
                    if oldest.value_mru > 0:
                        total_change = ((latest.value_mru - oldest.value_mru) / oldest.value_mru) * 100
                    else:
                        total_change = 0

                    comparison_data.append({
                        'asset': asset,
                        'latest': latest,
                        'oldest': oldest,
                        'total_change': total_change,
                        'days': len(prices)
                    })

                    # Add to chart data
                    chart_data['series'].append({
                        'name': asset.code,
                        'data': [float(p.value_mru) for p in reversed(prices)]
                    })

                    if not chart_data['dates']:
                        chart_data['dates'] = [p.date.strftime('%Y-%m-%d') for p in reversed(prices)]
            except Asset.DoesNotExist:
                pass

    context = {
        'all_assets': assets,
        'selected_codes': selected_codes,
        'comparison_data': comparison_data,
        'chart_data': json.dumps(chart_data),
        'days': days,
    }

    return render(request, 'comparison.html', context)

@login_required 
def statistics(request):
    """Show overall market statistics"""
    assets = Asset.objects.all()

    stats_data = []
    for asset in assets:
        prices = Price.objects.filter(asset=asset).order_by('-date')[:365]

        if not prices:
            continue

        price_values = [float(p.value_mru) for p in prices]

        # Calculate volatility (standard deviation)
        mean = sum(price_values) / len(price_values)
        variance = sum((x - mean) ** 2 for x in price_values) / len(price_values)
        volatility = variance ** 0.5

        stats_data.append({
            'asset': asset,
            'current': price_values[0],
            'max_year': max(price_values),
            'min_year': min(price_values),
            'avg_year': mean,
            'volatility': volatility,
            'data_points': len(prices)
        })

    context = {
        'stats_data': stats_data,
    }

    return render(request, 'statistics.html', context)


# --- NOUVELLE VUE DE LOGIN ---
class CustomLoginView(LoginView):
    template_name = 'login.html'  # On réutilise votre joli template
    redirect_authenticated_user = True  # Redirige si déjà connecté
    
    def get_success_url(self):
        # Redirige vers le tableau de bord public au lieu de l'admin
        return '/' 

def logout_view(request):
    logout(request)
    return redirect('/')


from django.shortcuts import render
from .models import Asset, Price

def calculator(request):
    """Advanced asset converter with categories and smart suggestions"""
    assets = Asset.objects.all()
    
    # Organize assets by category with latest prices
    currencies = []
    commodities = []
    
    for asset in assets:
        latest = Price.objects.filter(asset=asset).order_by('-date').first()
        if latest:
            asset_data = {
                'code': asset.code,
                'name': asset.name,
                'price': float(latest.value_mru),
                'category': asset.category,
                'date': latest.date,
                'formatted_price': f'{latest.value_mru:,.4f}'
            }
            
            if asset.category == 'currency':
                currencies.append(asset_data)
            else:
                commodities.append(asset_data)
    
    # Create popular conversion suggestions
    suggestions = []
    
    # If we have both currencies and commodities, create some suggestions
    if currencies and commodities:
        # Example: "How much Gold can you buy with 50,000 MRU?"
        if any(c['code'] == 'GOLD' for c in commodities):
            suggestions.append({
                'title': 'Gold Purchase Power',
                'description': 'See how much gold you can buy',
                'from_type': 'MRU',
                'to_type': 'GOLD',
                'amount': 50000
            })
        
        # Example: "Convert USD to local commodities"
        if any(c['code'] == 'USD' for c in currencies):
            suggestions.append({
                'title': 'Dollar Commodity Value',
                'description': 'Check USD purchasing power',
                'from_type': 'USD',
                'to_type': 'commodity',
                'amount': 1000
            })
    
    context = {
        'currencies': currencies,
        'commodities': commodities,
        'all_assets': currencies + commodities,
        'suggestions': suggestions,
        'total_assets': len(currencies) + len(commodities),
    }
    
    return render(request, 'calculator.html', context)