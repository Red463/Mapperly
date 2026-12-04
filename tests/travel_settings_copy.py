"""Check reading order, available space, and click targets on all three themes."""
from modern_theme import session

for theme in ('gatherly', 'original', 'modern'):
    lua=session("{theme='%s'}"%theme, show=False)
    lua.execute("""
        local labels,original={},A.Dialogs.Label
        A.Dialogs.Label=function(parent,text,...)
            local label=original(parent,text,...)
            labels[text]=label
            return label
        end
        A.ShowSettings()
        local page=A.NavigationSettings.pages.travel
        local title=labels['Travel methods for routing']
        assert(title and title.parent==page,'Travel needs a heading that identifies routing')
        local help=labels['Mapperly can use any method you leave on when planning a route. Turn a method off to exclude it.']
        assert(help and help.parent==page)
        local function y(f) return -f.point[5] end
        assert(y(title)<y(help) and y(help)+help.height<=y(A.boatsCheck))
        local status=A.NavigationSettings.flightStatus
        for _,b in ipairs({A.boatsCheck,A.zeppelinsCheck,A.airshipsCheck,A.flightsCheck,A.tramsCheck,A.liftsCheck}) do
            assert(b.parent==page and b.width==24 and b.height==24 and b.hit[2]<0)
            assert(y(b)+b.height<=y(status))
        end
        local tips=labels['Visit flight masters to record routes and fares. Select flights and board other transports yourself.']
        assert(y(status)+status.height<=y(tips) and y(tips)+tips.height<=page.height-3)
        assert(y(page)+page.height<=309) -- top of Done button
    """)
print('PASS: travel guidance above six clickable choices, secondary help and footer fit in every theme')
