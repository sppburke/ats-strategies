## Installing and running

Copy the `.cs` file of a strategy into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in the NinjaScript Editor (F5). The classes sit in a namespace of their own (`NinjaTrader.NinjaScript.Strategies.AtsOptimized`), so a class installs next to its replica and the author's builds without replacing anything. <<needs>>

Things to set by hand, because a NinjaScript class cannot set them or because the classes differ in them:

- **The bar period.** It is part of what was optimized and is not a class setting. The first lines of each file and the strategy's section below give the minutes for NQ/MNQ and for ES/MES.
- **The instrument family.** Distances in these classes are in ticks or points, as in the replicas, not shares of the daily range, so NQ/MNQ and ES/MES can need different values. The class defaults are the NQ/MNQ values; where ES/MES differ, the first lines of the file and the section list them.
- **The clock.** Time settings are in the platform's time zone. **The defaults are for a NinjaTrader set to US Central time** (the test machine's setting). On an Eastern-time platform add one hour to every time setting.
- **Size.** The classes do not share one size setting, and they were not given one: each sets the size of its orders as its replica does. Each strategy's section says how under "Size". Some have a class setting, some use NinjaTrader's own default quantity, and some send one-contract orders written into the code. Every back-test here is of the class at its default size, and each section says when a trade list holds anything but one-contract trades.
